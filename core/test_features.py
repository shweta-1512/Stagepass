import re,hmac
from unittest.mock import patch
from datetime import timedelta
from django.core import mail
from django.test import TransactionTestCase,override_settings
from django.utils.timezone import now
from rest_framework.test import APIClient
from .models import User,Booking,Event,Category
from .tickets import signer

@override_settings(EMAIL_HOST="test.invalid",RESEND_API_KEY="",EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class Features(TransactionTestCase):
    def setUp(self):
        self.c=APIClient()
        self.user=User.objects.create_user("guest",email="guest@example.org")
        self.e=Event.objects.create(category=Category.objects.create(name="Run"),title="Run",venue="Park",starts=now()+timedelta(days=1),capacity=2,price=100)
    def send(self,email,purpose):
        self.assertEqual(self.c.post("/api/code/",dict(email=email,purpose=purpose)).status_code,200)
        return re.search(r"[0-9]{6}",mail.outbox[-1].body).group()
    def test_auth(self):
        email="visitor@example.org"
        form=dict(username="visitor",email=email,password="Local!Random52Z")
        self.assertEqual(self.c.post("/api/register/",form).status_code,400)
        form["code"]=self.send(email,"register")
        self.assertEqual(self.c.post("/api/register/",form).status_code,201)
        welcome = mail.outbox[-1]
        self.assertEqual(welcome.subject, "Welcome to Stagepass! 🎉")
        html, mime = welcome.alternatives[0]
        self.assertEqual(mime, "text/html")
        for value in ("Hello Visitor,", "Explore Events", "/#events", "We’re excited to have you with us!", "Team Stagepass", "Moments worth experiencing."):
            self.assertIn(value, html)
            self.assertIn(value, welcome.body)
        data=dict(email=email,password="Other!Random4982",code=self.send(email,"reset"))
        otp = mail.outbox[-1]
        self.assertEqual(otp.subject, "Your Stagepass password reset code")
        for part in (otp.body, otp.alternatives[0][0]):
            self.assertIn("Hello Visitor,", part)
            self.assertIn(data["code"], part)
            self.assertIn("10 minutes", part)
        self.assertEqual(self.c.post("/api/reset/",data).status_code,200)
        confirmation = mail.outbox[-1]
        self.assertEqual(confirmation.subject, "Your Stagepass password has been reset")
        for part in (confirmation.body, confirmation.alternatives[0][0]):
            self.assertIn("Hello Visitor,", part)
            self.assertIn("/#login", part)
            self.assertNotIn(data["code"], part)
            self.assertNotIn(data["password"], part)
        self.assertEqual(self.c.post("/api/reset/",data).status_code,400)
        self.assertTrue(User.objects.get(username="visitor").check_password(data["password"]))
    def test_ticket(self):
        self.c.force_authenticate(self.user)
        b=self.c.post("/api/bookings/",dict(event=self.e.pk,quantity=1)).data
        self.assertIn("confirmed",mail.outbox[-1].subject)
        prefix="/api/tickets/"+str(b["id"])+"/"
        self.assertTrue(self.c.get(prefix+"qr/").content.startswith(b"\x89PNG"))
        self.assertTrue(self.c.get(prefix+"pdf/").content.startswith(b"%PDF"))
        check="/verify/"+signer.sign(str(b["id"]))+"/"
        self.assertContains(self.c.get(check),"Valid reservation")
        self.c.force_authenticate(User.objects.create_user("other"))
        self.assertEqual(self.c.get(prefix+"pdf/").status_code,404)
        self.c.force_authenticate(self.user)
        self.c.post("/api/bookings/"+str(b["id"])+"/cancel/")
        self.assertIn("cancelled",mail.outbox[-1].subject)
        self.assertContains(self.c.get(check),"Cancelled")
        self.assertEqual(self.c.get(prefix+"pdf/").status_code,404)
    @override_settings(RZ_KEY="rzp_test_demo",RZ_SECRET="demo")
    @patch("core.gateway.call")
    def test_payment(self,call):
        self.c.force_authenticate(self.user)
        call.return_value={"id":"order_one"}
        self.assertEqual(self.c.post("/api/checkout/",dict(event=self.e.pk,quantity=2)).status_code,200)
        url="/api/checkout/verify/"
        proof=dict(razorpay_order_id="order_one",razorpay_payment_id="pay_one",razorpay_signature="bad")
        self.assertEqual(self.c.post(url,proof).status_code,400)
        proof["razorpay_signature"]=hmac.digest(b"demo",b"order_one|pay_one","sha256").hex()
        call.return_value=dict(order_id="order_one",amount=20000,currency="INR",status="captured")
        result=self.c.post(url,proof)
        self.assertEqual(result.status_code,200)
        self.assertEqual(self.c.post(url,proof).data,result.data)
        self.assertEqual(Booking.objects.count(),1)
        call.return_value={"status":"processed"}
        self.assertEqual(self.c.post("/api/bookings/"+str(result.data["id"])+"/cancel/").status_code,200)
        self.assertEqual(self.e.available,2)
