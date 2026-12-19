import hmac,re,requests
from django.conf import settings
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils.timezone import now
from rest_framework import serializers as s,generics
from rest_framework.response import Response
from .models import Checkout,Event,Payment,Booking
from .access import notify

def call(path,data=None):
    if not settings.RZ_KEY or not settings.RZ_SECRET:
        raise s.ValidationError("Razorpay test keys are not configured.")
    try:
        response=requests.request("GET" if data is None else "POST","https://api.razorpay.com/v1/"+path,auth=(settings.RZ_KEY,settings.RZ_SECRET),json=data,timeout=8)
        response.raise_for_status()
        return response.json()
    except (requests.RequestException,ValueError):
        raise s.ValidationError("Razorpay could not confirm this operation. Check the test dashboard before retrying.")

class Purchase(s.Serializer):
    event=s.IntegerField(min_value=1)
    quantity=s.IntegerField(min_value=1,max_value=100000)
class Start(generics.GenericAPIView):
    serializer_class=Purchase
    def post(self,request):
        f=self.get_serializer(data=request.data)
        f.is_valid(raise_exception=True)
        d=f.validated_data
        event=get_object_or_404(Event,pk=d["event"],active=True,starts__gt=now())
        if d["quantity"]>event.available or event.price<=0:raise s.ValidationError("Check price and availability.")
        amount=int(event.price*100)*d["quantity"]
        order=call("orders",{"amount":amount,"currency":"INR"})
        Checkout.objects.create(order=order["id"],user=request.user,event=event,quantity=d["quantity"],paise=amount)
        return Response(dict(key=settings.RZ_KEY,order_id=order["id"],amount=amount))

class Proof(s.Serializer):
    razorpay_order_id=s.RegexField(r"^order_[a-zA-Z0-9]+$")
    razorpay_payment_id=s.RegexField(r"^pay_[a-zA-Z0-9]+$")
    razorpay_signature=s.CharField(max_length=128)
class Verify(generics.GenericAPIView):
    serializer_class=Proof
    @transaction.atomic
    def post(self,request):
        f=self.get_serializer(data=request.data)
        f.is_valid(raise_exception=True)
        d=f.validated_data
        co=get_object_or_404(Checkout.objects.select_for_update(),pk=d["razorpay_order_id"],user=request.user)
        pid=d["razorpay_payment_id"]
        expected=hmac.digest(settings.RZ_SECRET.encode(),(co.pk+"|"+pid).encode(),"sha256").hex()
        if not settings.RZ_SECRET or not hmac.compare_digest(expected.encode(),d["razorpay_signature"].encode()):raise s.ValidationError("Invalid payment signature.")
        if co.payment_id:
            if co.payment.booking_id:return Response({"id":co.payment.booking_id})
            return Response({"detail":"Refund requested."},status=409)
        result=call("payments/"+pid)
        if (result.get("order_id"),result.get("amount"),result.get("currency"),result.get("status"))!=(co.pk,co.paise,"INR","captured"):
            raise s.ValidationError("Payment not captured. Check the test dashboard.")
        e=Event.objects.select_for_update().get(pk=co.event_id)
        ok=e.active and e.starts>now() and e.available>=co.quantity and int(e.price*100)*co.quantity==co.paise
        from decimal import Decimal
        amount=Decimal(co.paise)/100
        booking=None
        if ok:
            booking=Booking.objects.create(event=e,user=request.user,quantity=co.quantity,total=amount)
            notify(booking)
        else:call("payments/"+pid+"/refund",{"amount":co.paise})
        co.payment=Payment.objects.create(user=request.user,event=e,amount=amount,booking=booking,gateway_id=pid,status="success" if ok else "refunding")
        co.save(update_fields=["payment"])
        if not ok:return Response({"detail":"Availability changed. Test refund requested."},status=409)
        return Response({"id":booking.pk})
