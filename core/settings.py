import os, secrets
from pathlib import Path
from datetime import timedelta

BASE = Path(__file__).resolve().parent.parent
from dotenv import load_dotenv
load_dotenv(BASE / ".env")
ON_VERCEL = os.getenv("VERCEL") == "1"
DEBUG = not ON_VERCEL and os.getenv("DEBUG", "1") == "1"
if DEBUG and not os.getenv("SECRET_KEY"):
    key = BASE / ".localkey"
    if not key.exists():
        key.write_text(secrets.token_urlsafe(50))
    SECRET_KEY = key.read_text()
else:
    SECRET_KEY = os.environ["SECRET_KEY"]
ALLOWED_HOSTS = os.getenv("HOSTS", "localhost,127.0.0.1").split(",")
ROOT_URLCONF = "core.urls"
INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.staticfiles",
    "rest_framework",
    "drf_spectacular",
    "core",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
DATABASES = {
    "default": dict(
        ENGINE="django.db.backends.postgresql",
        NAME=os.getenv("PGDATABASE", "stagepass"),
        USER=os.getenv("PGUSER", "postgres"),
        HOST=os.getenv("PGHOST", "127.0.0.1"),
        PORT=os.getenv("PGPORT", "5432"),
        PASSWORD=os.getenv("PGPASSWORD", ""),
    )
}
TIME_ZONE = "Asia/Kolkata"
USE_TZ = True
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE / "static"]
STATIC_ROOT = BASE / "collected"
TEMPLATES = [
    dict(
        BACKEND="django.template.backends.django.DjangoTemplates",
        DIRS=[BASE / "frontend"],
        APP_DIRS=True,
    )
]
REST_FRAMEWORK = dict(
    DEFAULT_AUTHENTICATION_CLASSES=[
        "rest_framework_simplejwt.authentication.JWTAuthentication"
    ],
    DEFAULT_PERMISSION_CLASSES=["rest_framework.permissions.IsAuthenticated"],
    DEFAULT_SCHEMA_CLASS="drf_spectacular.openapi.AutoSchema",
)
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=30),
    "CHECK_REVOKE_TOKEN": True,
}
SPECTACULAR_SETTINGS = dict(
    TITLE="Stagepass API", VERSION="1.0", SERVE_INCLUDE_SCHEMA=False
)
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation." + n + "Validator"}
    for n in [
        "MinimumLength",
        "CommonPassword",
        "NumericPassword",
        "UserAttributeSimilarity",
    ]
]

DEFAULT_AUTO_FIELD = "django.db.models.AutoField"

import dj_database_url
if os.getenv("DATABASE_URL"):
    DATABASES["default"]=dj_database_url.config(conn_max_age=60,conn_health_checks=True)
if os.getenv("RENDER_EXTERNAL_HOSTNAME"):
    ALLOWED_HOSTS.append(os.environ["RENDER_EXTERNAL_HOSTNAME"])
if not DEBUG:
    SECURE_PROXY_SSL_HEADER=("HTTP_X_FORWARDED_PROTO","https")
    SECURE_SSL_REDIRECT=True
    SESSION_COOKIE_SECURE=CSRF_COOKIE_SECURE=True
    MIDDLEWARE.insert(1,"whitenoise.middleware.WhiteNoiseMiddleware")
EMAIL_HOST=os.getenv("EMAIL_HOST","")
EMAIL_PORT=int(os.getenv("EMAIL_PORT","587"))
EMAIL_HOST_USER=os.getenv("EMAIL_HOST_USER","")
EMAIL_HOST_PASSWORD=os.getenv("EMAIL_HOST_PASSWORD","")
EMAIL_USE_SSL=EMAIL_PORT==465
EMAIL_USE_TLS=not EMAIL_USE_SSL
EMAIL_TIMEOUT=8
DEFAULT_FROM_EMAIL=os.getenv("DEFAULT_FROM_EMAIL") or EMAIL_HOST_USER or "stagepass@localhost"
EMAIL_FILE_PATH=BASE/".mail"
EMAIL_BACKEND="django.core.mail.backends.smtp.EmailBackend" if EMAIL_HOST else "django.core.mail.backends.filebased.EmailBackend"
RESEND_API_KEY=os.getenv("RESEND_API_KEY","")
if not DEBUG and not EMAIL_HOST: EMAIL_BACKEND="django.core.mail.backends.dummy.EmailBackend"
RZ_KEY=os.getenv("RAZORPAY_KEY_ID","")
RZ_SECRET=os.getenv("RAZORPAY_KEY_SECRET","")
if RZ_KEY and not RZ_KEY.startswith("rzp_test_"): raise RuntimeError("Only Razorpay test keys are supported")
PUBLIC_URL=os.getenv("PUBLIC_URL","").rstrip("/")

WSGI_APPLICATION="core.wsgi.application"
if not DEBUG:
    ALLOWED_HOSTS+=["healthcheck.railway.app",os.getenv("RAILWAY_PUBLIC_DOMAIN","localhost")]
    SECURE_REDIRECT_EXEMPT=[r"^health/$"]
    if os.getenv("RAILWAY_PUBLIC_DOMAIN") and not PUBLIC_URL:PUBLIC_URL="https://"+os.environ["RAILWAY_PUBLIC_DOMAIN"]

if ON_VERCEL:
    if not os.getenv("DATABASE_URL"):
        raise RuntimeError("Configure a PostgreSQL DATABASE_URL in Vercel.")
    DATABASES["default"].update(CONN_MAX_AGE=0, DISABLE_SERVER_SIDE_CURSORS=True)
    DATABASES["default"].setdefault("OPTIONS", {})["prepare_threshold"] = None
    domains = [os.getenv(k) for k in ("VERCEL_PROJECT_PRODUCTION_URL", "VERCEL_URL", "VERCEL_BRANCH_URL")]
    ALLOWED_HOSTS.extend(domain for domain in domains if domain)
    if not PUBLIC_URL and any(domains):
        PUBLIC_URL = "https://" + next(domain for domain in domains if domain)
