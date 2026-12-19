import uuid
from django.db import models as m
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator


class Category(m.Model):
    name = m.CharField(max_length=60, unique=True)

    def __str__(self):
        return self.name


class Event(m.Model):
    organizer = m.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=m.SET_NULL,
        related_name="assigned_events",
    )
    title = m.CharField(max_length=120)
    venue = m.CharField(max_length=180)
    description = m.TextField()
    image = m.URLField(blank=True, max_length=500)
    category = m.ForeignKey(Category, on_delete=m.PROTECT)
    starts = m.DateTimeField()
    price = m.DecimalField(
        max_digits=9, decimal_places=2, validators=[MinValueValidator(0)]
    )
    capacity = m.PositiveIntegerField(validators=[MinValueValidator(1)])
    active = m.BooleanField(default=True)

    class Meta:
        ordering = ["starts", "id"]
        constraints = [
            m.CheckConstraint(
                condition=m.Q(capacity__gt=0, price__gte=0), name="valid_event"
            )
        ]

    @property
    def available(self) -> int:
        if hasattr(self, "reserved_quantity"):
            return self.capacity - (self.reserved_quantity or 0)
        return self.capacity - (
            self.orders.filter(cancelled=False).aggregate(n=m.Sum("quantity"))["n"] or 0
        )


class Booking(m.Model):
    id = m.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = m.ForeignKey(User, on_delete=m.PROTECT)
    event = m.ForeignKey(Event, on_delete=m.PROTECT, related_name="orders")
    quantity = m.PositiveIntegerField(validators=[MinValueValidator(1)])
    total = m.DecimalField(max_digits=20, decimal_places=2)
    created = m.DateTimeField(auto_now_add=True)
    cancelled = m.BooleanField(default=False)

    class Meta:
        ordering = ["-created"]
        constraints = [
            m.CheckConstraint(
                condition=m.Q(quantity__gt=0, total__gte=0), name="valid_order"
            )
        ]


class Message(m.Model):
    name = m.CharField(max_length=100)
    email = m.EmailField()
    body = m.CharField(max_length=2000)
    created = m.DateTimeField(auto_now_add=True)
    resolved = m.BooleanField(default=False)


class Payment(m.Model):
    reference = m.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = m.ForeignKey(User, on_delete=m.PROTECT)
    event = m.ForeignKey(Event, on_delete=m.PROTECT)
    booking = m.OneToOneField(Booking, null=True, on_delete=m.PROTECT)
    amount = m.DecimalField(max_digits=20, decimal_places=2)
    status = m.CharField(
        max_length=10,
        choices=[
            ("success", "Success"),
            ("failed", "Failed"),
            ("refunded", "Refunded"),("refunding","Refund requested"),
        ],
    )
    created = m.DateTimeField(auto_now_add=True)

    gateway_id=m.CharField(max_length=100,unique=True,null=True,blank=True)

class Challenge(m.Model):
    email=m.EmailField()
    purpose=m.CharField(max_length=10)
    digest=m.CharField(max_length=64)
    sent=m.DateTimeField()
    tries=m.PositiveIntegerField(default=0)
    class Meta:
        constraints=[m.UniqueConstraint(fields=['email','purpose'],name='one_challenge')]

class Checkout(m.Model):
    order=m.CharField(primary_key=True,max_length=100)
    user=m.ForeignKey(User,on_delete=m.CASCADE)
    event=m.ForeignKey(Event,on_delete=m.PROTECT)
    quantity=m.PositiveIntegerField()
    paise=m.BigIntegerField()
    created=m.DateTimeField(auto_now_add=True)
    payment=m.OneToOneField(Payment,null=True,on_delete=m.PROTECT)
