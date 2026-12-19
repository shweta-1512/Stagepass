from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from django.db import connections
from django.test import TransactionTestCase
from django.utils.timezone import now
from rest_framework.test import APIClient
from .models import *


class BookingTests(TransactionTestCase):
    def setUp(self):
        self.user = User.objects.create_user("guest")
        self.e = Event.objects.create(
            category=Category.objects.create(name="Arts"),
            title="Jazz",
            venue="Hall",
            description="Quartet",
            starts=now() + timedelta(days=1),
            capacity=2,
            price=90,
        )
        self.c = APIClient()
        self.c.force_authenticate(self.user)

    def book(self, n):
        return self.c.post("/api/bookings/", dict(event=self.e.id, quantity=n))

    def test_race(self):
        def reserve(_):
            try:
                client = APIClient()
                client.force_authenticate(self.user)
                return client.post(
                    "/api/bookings/", dict(event=self.e.id, quantity=2)
                ).status_code
            finally:
                connections.close_all()

        with ThreadPoolExecutor(2) as pool:
            self.assertEqual(sorted(pool.map(reserve, range(2))), [201, 400])
        self.assertEqual(self.e.available, 0)

    def test_rules(self):
        self.assertEqual(APIClient().post("/api/bookings/", {}).status_code, 401)
        for n in (0, -1, 3):
            self.assertEqual(self.book(n).status_code, 400)
        b = self.book(2).data
        self.assertEqual(str(b["total"]), "180.00")
        url = "/api/bookings/" + str(b["id"]) + "/"
        self.c.force_authenticate(User.objects.create_user("other"))
        self.assertEqual(self.c.get(url).status_code, 404)
        self.assertEqual(self.c.post(url + "cancel/").status_code, 404)
        self.assertEqual(self.c.post("/api/events/", {}).status_code, 403)
        self.c.force_authenticate(User.objects.create_user("staff", is_staff=True))
        self.assertEqual(
            self.c.patch(f"/api/events/{self.e.id}/", {"capacity": 1}).status_code, 400
        )
        self.assertEqual(self.c.get("/api/stats/").data["confirmed"], 1)
        self.c.force_authenticate(self.user)
        for status in (200, 400):
            self.assertEqual(self.c.post(url + "cancel/").status_code, status)
        self.assertEqual(self.e.available, 2)

    def test_closed(self):
        self.e.active = False
        self.e.save()
        self.assertEqual(self.book(1).status_code, 400)
        self.e.active = True
        self.e.starts = now() - timedelta(hours=1)
        self.e.save()
        self.assertEqual(self.book(1).status_code, 400)

    def test_support(self):
        guest = APIClient()
        url = "/api/messages/"
        r = guest.post(
            url,
            dict(
                name="Guest", email="guest@example.org", body="Question", resolved=True
            ),
        )
        self.assertEqual(r.status_code, 201)
        self.assertFalse(r.data["resolved"])
        self.assertEqual(self.c.get(url).status_code, 403)
        self.c.force_authenticate(User.objects.create_user("staff", is_staff=True))
        self.assertEqual(len(self.c.get(url).data), 1)
        self.assertTrue(
            self.c.post(url + str(r.data["id"]) + "/resolve/").data["resolved"]
        )

    def test_payment(self):
        r = self.c.post("/api/bookings/decline/", dict(event=self.e.pk, quantity=2))
        self.assertEqual(r.data["status"], "failed")
        self.assertEqual(self.e.available, 2)
        b = self.book(2).data
        self.assertEqual(b["payment"]["status"], "success")
        self.assertNotEqual(r.data["reference"], b["payment"]["reference"])
        self.assertEqual(
            self.c.post("/api/bookings/" + str(b["id"]) + "/cancel/").data["payment"][
                "status"
            ],
            "refunded",
        )
        self.c.force_authenticate(User.objects.create_user("other"))
        self.assertEqual(len(self.c.get("/api/payments/").data), 0)

    def test_organizer(self):
        self.book(1)
        host = User.objects.create_user("host")
        role = f"/api/users/{host.pk}/organizer/"
        self.c.force_authenticate(host)
        self.assertEqual(self.c.post(role, {"enabled": True}).status_code, 403)
        admin = User.objects.create_user("admin", is_staff=True)
        self.c.force_authenticate(admin)
        self.assertEqual(self.c.post(role, {"enabled": True}).status_code, 200)
        url = f"/api/events/{self.e.pk}/"
        self.c.force_authenticate(host)
        self.assertEqual(self.c.patch(url, {"title": "Bad"}).status_code, 404)
        self.assertEqual(len(self.c.get("/api/bookings/?all=1").data), 0)
        self.c.force_authenticate(admin)
        self.assertEqual(self.c.patch(url, {"organizer": host.pk}).status_code, 200)
        self.c.force_authenticate(host)
        self.assertEqual(self.c.patch(url, {"title": "New"}).status_code, 200)
        self.assertEqual(len(self.c.get("/api/bookings/?all=1").data), 1)
        self.assertEqual(self.c.get("/api/users/").status_code, 403)
        data = dict(
            title="Cinema",
            category=self.e.category_id,
            starts=self.e.starts.isoformat(),
            capacity=10,
            price=5,
            venue="Hall",
            description="Film",
        )
        r = self.c.post("/api/events/", data)
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Event.objects.get(pk=r.data["id"]).organizer, host)
