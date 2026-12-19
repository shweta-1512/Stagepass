import logging,secrets
from datetime import timedelta
from django.conf import settings
from django.core.mail import send_mail
from django.utils.crypto import salted_hmac,constant_time_compare
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from django.utils.timezone import now,localtime
from rest_framework import serializers as s,generics,permissions
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from .models import Challenge,User

def mail(email,title,body,**options):
    if not email:return
    try:
        from .emails import render_email
        body, html = render_email(title, body, **options)
        subject = "Welcome to Stagepass! 🎉" if title == "Welcome" else "Stagepass | " + title
        if options.get("purpose") == "reset":
            subject = "Your Stagepass password reset code"
        elif title == "Password changed":
            subject = "Your Stagepass password has been reset"
        if settings.RESEND_API_KEY:
            import requests
            response=requests.post("https://api.resend.com/emails",headers={"Authorization":"Bearer "+settings.RESEND_API_KEY},json={"from":settings.DEFAULT_FROM_EMAIL,"to":[email],"subject":subject,"text":body,"html":html},timeout=8)
            return response.ok
        return send_mail(subject,body,None,[email],html_message=html)==1
    except Exception:
        logging.getLogger(__name__).warning("Stagepass email delivery failed")
        return False

def notify(b,cancel=False):
    def send():
        title="Booking cancelled" if cancel else "Booking confirmed"
        mail(b.user.email,title,f"{title}\n{b.event.title}\n{localtime(b.event.starts):%d %b %Y, %H:%M} IST\n{b.event.venue}\nTickets: {b.quantity}\nINR {b.total}\nBooking ID: {b.pk}\nOpen Stagepass > My bookings for details.", user=b.user, booking=b)
    transaction.on_commit(send)

def digest(email,purpose,code):
    return salted_hmac("stagepass-code",f"{email}|{purpose}|{code}",algorithm="sha256").hexdigest()

def consume(email,purpose,code):
    with transaction.atomic():
        c=Challenge.objects.select_for_update().filter(email=email.lower(),purpose=purpose,tries__lt=5,sent__gt=now()-timedelta(minutes=10)).first()
        if c:
            if constant_time_compare(c.digest,digest(c.email,purpose,code)):
                c.delete()
                return
            c.tries+=1
            c.save()
    raise s.ValidationError("Invalid or expired code. Request a new one.")

class Limit(AnonRateThrottle):
    rate="12/min"
class CodeForm(s.Serializer):
    email=s.EmailField()
    purpose=s.ChoiceField(choices=["register","reset"])
class Public(generics.GenericAPIView):
    authentication_classes=[]
    permission_classes=[permissions.AllowAny]
    throttle_classes=[Limit]
    def fields_for(self,request):
        form=self.get_serializer(data=request.data)
        form.is_valid(raise_exception=True)
        return form.validated_data

class SendCode(Public):
    serializer_class=CodeForm
    def post(self,request):
        d=self.fields_for(request)
        if not settings.DEBUG and not (settings.RESEND_API_KEY or settings.EMAIL_HOST):return Response({"detail":"Email verification is not configured on this server."},status=503)
        email=d["email"].lower()
        purpose=d["purpose"]
        ok=Response({"detail":"Check your inbox if eligible.","local":not (settings.EMAIL_HOST or settings.RESEND_API_KEY)})
        users=User.objects.filter(email__iexact=email)
        recipient = None
        if purpose == "reset":
            matches = list(users.filter(is_active=True)[:2])
            if len(matches) != 1:
                return ok
            recipient = matches[0]
        elif users.exists():
            return ok
        code=f"{secrets.randbelow(1000000):06d}"
        with transaction.atomic():
            c,new=Challenge.objects.select_for_update().get_or_create(email=email,purpose=purpose,defaults=dict(sent=now(),digest=""))
            if not new and c.sent>now()-timedelta(seconds=60):return ok
            c.digest=digest(email,purpose,code)
            c.sent=now()
            c.tries=0
            c.save()
        if not mail(email,"Verification code",f"Your {purpose} code is {code}. It expires in 10 minutes. Do not share it.", code=code, purpose=purpose, user=recipient):
            c.delete()
            return Response({"detail":"Email unavailable. Please try again later."},status=503)
        return ok

class ResetForm(s.Serializer):
    email=s.EmailField()
    code=s.RegexField(r"^[0-9]{6}$")
    password=s.CharField(write_only=True,trim_whitespace=False,max_length=128)
class Reset(Public):
    serializer_class=ResetForm
    def post(self,request):
        d=self.fields_for(request)
        consume(d["email"],"reset",d["code"])
        users=User.objects.filter(email__iexact=d["email"],is_active=True)
        if users.count()!=1:raise s.ValidationError("Unable to reset password.")
        user=users.get()
        try:validate_password(d["password"],user)
        except Exception as exc:raise s.ValidationError("Choose a stronger password and request a new code.") from exc
        user.set_password(d["password"])
        user.save(update_fields=["password"])
        mail(user.email,"Password changed","Your Stagepass password was updated.", user=user)
        return Response({"detail":"Password updated."})
