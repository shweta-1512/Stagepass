from . import access, tickets, gateway
from django.conf import settings
from django.urls import path, include
from django.views.generic import TemplateView
from django.contrib.auth.password_validation import validate_password
from django.db import transaction, IntegrityError
from django.db.models import Q, Sum, Count, Exists, OuterRef, Prefetch
from django.db.models.deletion import ProtectedError
from django.utils.timezone import now
from django.shortcuts import get_object_or_404
from rest_framework import serializers as s, viewsets, generics, permissions as p
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.routers import SimpleRouter
from rest_framework_simplejwt.views import TokenObtainPairView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from drf_spectacular.utils import extend_schema, OpenApiParameter
from .models import User, Category, Event, Booking


from django.contrib.auth.models import Group
from rest_framework import mixins
from .models import Payment, Message


def organizer(u) -> bool:
    return u.is_authenticated and u.groups.filter(name="Organizers").exists()


class Manager(p.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_staff or organizer(request.user)


class Member(s.ModelSerializer):
    is_organizer = s.SerializerMethodField()

    def get_is_organizer(self, obj) -> bool:
        return obj.organizer_flag if hasattr(obj, "organizer_flag") else organizer(obj)

    class Meta:
        model = User
        fields = ["id", "username", "email", "is_staff", "is_organizer", "password"]
        read_only_fields = ["is_staff"]
        extra_kwargs = {
            "password": {"write_only": True, "trim_whitespace": False},
            "email": {"required": True, "allow_blank": False},
        }

    def validate(self, data):
        validate_password(
            data["password"], User(username=data["username"], email=data["email"])
        )
        return data

    def create(self, data):
        return User.objects.create_user(**data)


class Signup(Member):
    code=s.RegexField(r"^[0-9]{6}$",write_only=True)
    class Meta(Member.Meta):
        fields=Member.Meta.fields+["code"]
    def create(self,data):
        email=data["email"].lower()
        access.consume(email,"register",data.pop("code"))
        if User.objects.filter(email__iexact=email).exists():raise s.ValidationError("Email already registered.")
        user=User.objects.create_user(**data)
        access.mail(email,"Welcome","Your email is verified. You can now sign in to Stagepass.", user=user)
        return user

class Register(generics.CreateAPIView):
    authentication_classes=[]
    throttle_classes=[access.Limit]
    serializer_class = Signup
    permission_classes = [p.AllowAny]


class Profile(generics.RetrieveAPIView):
    serializer_class = Member

    def get_object(self):
        return self.request.user


class Members(generics.ListAPIView):
    permission_classes = [p.IsAdminUser]
    serializer_class = Member
    queryset = User.objects.annotate(
        organizer_flag=Exists(Group.objects.filter(user=OuterRef("pk"), name="Organizers"))
    ).order_by("username")


class CategoryData(s.ModelSerializer):
    class Meta:
        model = Category
        fields = "__all__"


class Listing(s.ModelSerializer):
    organizer = s.PrimaryKeyRelatedField(
        queryset=User.objects.filter(groups__name="Organizers"),
        allow_null=True,
        required=False,
    )

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get("request")
        if request and not request.user.is_staff and not getattr(self.context.get("view"),"swagger_fake_view",False):
            fields.pop("organizer", None)
        return fields

    category_name = s.CharField(source="category.name", read_only=True)

    class Meta:
        model = Event
        fields = [
            "id",
            "title",
            "organizer",
            "category",
            "category_name",
            "description",
            "venue",
            "image",
            "starts",
            "capacity",
            "available",
            "price",
            "active",
        ]

    def validate(self, data):
        if (
            self.instance
            and data.get("capacity", self.instance.capacity)
            < self.instance.capacity - self.instance.available
        ):
            raise s.ValidationError("Capacity is below the number of reserved tickets.")
        return data


class Catalog(viewsets.ModelViewSet):
    def get_permissions(self):
        return [] if self.action in ["list", "retrieve"] else [p.IsAdminUser()]

    @transaction.atomic
    def update(self, *a, **kw):
        return super().update(*a, **kw)

    @transaction.atomic
    def destroy(self, *a, **kw):
        try:
            return super().destroy(*a, **kw)
        except (ProtectedError, IntegrityError):
            raise s.ValidationError(
                "Record in use. Deactivate the event or reassign its category first."
            )


class Categories(Catalog):
    queryset = Category.objects.order_by("name")
    serializer_class = CategoryData


class Search(s.Serializer):
    search = s.CharField(required=False, allow_blank=True)
    category = s.IntegerField(required=False)
    date = s.DateField(required=False)
    all = s.BooleanField(default=False)


class Events(Catalog):
    def get_permissions(self):
        return [] if self.action in ["list", "retrieve"] else [Manager()]

    def perform_create(self, serializer):
        if self.request.user.is_staff:
            serializer.save()
        else:
            serializer.save(organizer=self.request.user)

    queryset = Event.objects.all()
    serializer_class = Listing

    @extend_schema(parameters=[Search])
    def list(self, *a, **kw):
        return super().list(*a, **kw)

    def get_queryset(self):
        qs = Event.objects.all()
        if self.action in ["update", "partial_update", "destroy"]:
            return (
                qs
                if self.request.user.is_staff
                else qs.filter(organizer=self.request.user)
            ).select_for_update()
        filters = Search(data=self.request.query_params)
        filters.is_valid(raise_exception=True)
        d = filters.validated_data
        if d["all"] and organizer(self.request.user) and not self.request.user.is_staff:
            qs = qs.filter(organizer=self.request.user)
        elif not (
            self.request.user.is_staff and (d["all"] or self.action == "retrieve")
        ):
            qs = qs.filter(active=True, starts__gt=now())
        if "category" in d:
            qs = qs.filter(category=d["category"])
        if "date" in d:
            qs = qs.filter(starts__date=d["date"])
        term = d.get("search", "")
        if self.action in ("list", "retrieve"):
            qs = qs.annotate(reserved_quantity=Sum(
                "orders__quantity", filter=Q(orders__cancelled=False)
            ))
        return qs.select_related("category").filter(
            Q(title__icontains=term) | Q(venue__icontains=term)
        )


class Receipt(s.ModelSerializer):
    class Meta:
        model = Payment
        fields = ["gateway_id","reference", "status", "amount", "created", "event", "booking"]


class Order(s.ModelSerializer):
    payment = Receipt(read_only=True)

    details = Listing(source="event", read_only=True)
    customer = s.CharField(source="user.username", read_only=True)

    class Meta:
        model = Booking
        fields = [
            "id",
            "event",
            "details",
            "customer",
            "payment",
            "quantity",
            "total",
            "created",
            "cancelled",
        ]
        read_only_fields = ["total", "cancelled"]

    @transaction.atomic
    def create(self, data):
        e = get_object_or_404(Event.objects.select_for_update(), pk=data["event"].pk)
        if not e.active or e.starts <= now():
            raise s.ValidationError("Booking has closed.")
        if data["quantity"] > e.available:
            raise s.ValidationError("Not enough tickets available.")
        booking = Booking.objects.create(
            user=self.context["request"].user,
            event=e,
            quantity=data["quantity"],
            total=e.price * data["quantity"],
        )

        Payment.objects.create(
            user=booking.user,
            event=e,
            amount=booking.total,
            status="success",
            booking=booking,
        )
        access.notify(booking)
        return booking


class Orders(viewsets.ModelViewSet):
    @extend_schema(request=Order, responses={201: Receipt})
    @action(detail=False, methods=["post"])
    @transaction.atomic
    def decline(self, request):
        """Record a simulated decline without reserving seats."""
        form = self.get_serializer(data=request.data)
        form.is_valid(raise_exception=True)
        data = form.validated_data
        event = get_object_or_404(
            Event.objects.select_for_update(),
            pk=data["event"].pk,
            active=True,
            starts__gt=now(),
        )
        if data["quantity"] > event.available:
            raise s.ValidationError("Not enough tickets available.")
        attempt = Payment.objects.create(
            user=request.user,
            event=event,
            amount=event.price * data["quantity"],
            status="failed",
        )
        return Response(Receipt(attempt).data, status=201)

    http_method_names = ["get", "post", "head", "options"]
    serializer_class = Order
    queryset = Booking.objects.all()

    @extend_schema(parameters=[OpenApiParameter("all", bool, description="Staff see all bookings. Organizers see assigned events only.")])
    def list(self, *a, **kw):
        return super().list(*a, **kw)

    def get_queryset(self):
        qs = Booking.objects.select_related("event__category", "user")
        if self.action == "list":
            qs = Booking.objects.select_related("user", "payment").prefetch_related(
                Prefetch("event", queryset=Event.objects.select_related("category").annotate(
                    reserved_quantity=Sum("orders__quantity", filter=Q(orders__cancelled=False))
                ))
            )
        u = self.request.user
        if u.is_staff and (
            self.action != "list" or self.request.query_params.get("all") == "1"
        ):
            return qs
        if (
            self.action == "list"
            and self.request.query_params.get("all") == "1"
            and organizer(u)
        ):
            return qs.filter(event__organizer=u)
        return qs.filter(user=u)

    @extend_schema(request=None, responses=Order)
    @action(detail=True, methods=["post"])
    @transaction.atomic
    def cancel(self, request, pk=None):
        order = self.get_object()
        event = Event.objects.select_for_update().get(pk=order.event_id)
        if event.starts <= now() or not Booking.objects.filter(
            pk=pk, cancelled=False
        ).update(cancelled=True):
            raise s.ValidationError("Booking already cancelled or event started.")
        payment=Payment.objects.filter(booking=order).first()
        if payment:
            if payment.gateway_id:
                result=gateway.call("payments/"+payment.gateway_id+"/refund",{"amount":int(payment.amount*100)})
                payment.status="refunded" if result.get("status")=="processed" else "refunding"
            else:payment.status="refunded"
            payment.save(update_fields=["status"])
        access.notify(order,True)
        return Response(Order(self.get_object()).data)


class Report(s.Serializer):
    users = s.IntegerField()
    events = s.IntegerField()
    upcoming = s.IntegerField()
    bookings = s.IntegerField()
    confirmed = s.IntegerField()
    cancelled = s.IntegerField()
    breakdown = Listing(many=True)


class Stats(generics.RetrieveAPIView):
    permission_classes = [p.IsAdminUser]
    serializer_class = Report

    def get_object(self):
        breakdown = list(Event.objects.select_related("category").annotate(
            reserved_quantity=Sum("orders__quantity", filter=Q(orders__cancelled=False)),
            order_count=Count("orders"),
            cancelled_count=Count("orders", filter=Q(orders__cancelled=True)),
        ).order_by("starts", "pk"))
        total = sum(e.order_count for e in breakdown)
        cancelled = sum(e.cancelled_count for e in breakdown)
        current = now()
        return dict(
            users=User.objects.count(), events=len(breakdown),
            upcoming=sum(e.active and e.starts > current for e in breakdown),
            bookings=total, confirmed=total - cancelled, cancelled=cancelled,
            breakdown=breakdown,
        )


class RoleData(s.Serializer):
    enabled = s.BooleanField()


class Role(generics.GenericAPIView):
    permission_classes = [p.IsAdminUser]
    serializer_class = RoleData

    @transaction.atomic
    def post(self, request, pk):
        form = self.get_serializer(data=request.data)
        form.is_valid(raise_exception=True)
        user = get_object_or_404(
            User.objects.select_for_update(), pk=pk, is_staff=False
        )
        group, _ = Group.objects.get_or_create(name="Organizers")
        if form.validated_data["enabled"]:
            user.groups.add(group)
        else:
            user.groups.remove(group)
            user.assigned_events.update(organizer=None)
        return Response(form.data)


class Mail(s.ModelSerializer):
    class Meta:
        model = Message
        fields = ["id", "name", "email", "body", "created", "resolved"]
        read_only_fields = ["resolved"]


class Inbox(mixins.CreateModelMixin, mixins.ListModelMixin, viewsets.GenericViewSet):
    queryset = Message.objects.order_by("-created")
    serializer_class = Mail

    def get_permissions(self):
        return [] if self.action == "create" else [p.IsAdminUser()]

    @extend_schema(request=None, responses=Mail)
    @action(detail=True, methods=["post"])
    def resolve(self, request, pk=None):
        msg = self.get_object()
        msg.resolved = True
        msg.save()
        return Response(Mail(msg).data)


class Payments(mixins.ListModelMixin, viewsets.GenericViewSet):
    serializer_class = Receipt
    queryset = Payment.objects.order_by("-created")

    def get_queryset(self):
        return self.queryset.filter(user=self.request.user)


router = SimpleRouter()
router.register("messages", Inbox)
router.register("payments", Payments)
for name, view in [
    ("events", Events),
    ("categories", Categories),
    ("bookings", Orders),
]:
    router.register(name, view)
from django.http import FileResponse, JsonResponse


def favicon(request):
    return FileResponse(
        (settings.BASE / "static" / "favicon.ico").open("rb"),
        content_type="image/x-icon",
    )



urlpatterns = [path('health/',lambda request:JsonResponse({'ok':True})),
    path("favicon.ico", favicon),
    path("api/code/",access.SendCode.as_view()),
    path("api/reset/",access.Reset.as_view()),
    path("api/checkout/",gateway.Start.as_view()),
    path("api/checkout/verify/",gateway.Verify.as_view()),
    path("api/tickets/<uuid:pk>/<str:kind>/",tickets.download),
    path("verify/<str:token>/",tickets.validate),
    path("api/users/<int:pk>/organizer/", Role.as_view()),
    path("", TemplateView.as_view(template_name="index.html",extra_context={"gateway_enabled":bool(settings.RZ_KEY and settings.RZ_SECRET)})),
    path("api/", include(router.urls)),
    path("schema/", SpectacularAPIView.as_view(), name="schema"),
    path("docs/", SpectacularSwaggerView.as_view(url_name="schema")),
] + [
    path("api/" + n + "/", v.as_view())
    for n, v in [
        ("register", Register),
        ("login", TokenObtainPairView),
        ("profile", Profile),
        ("users", Members),
        ("stats", Stats),
    ]
]
