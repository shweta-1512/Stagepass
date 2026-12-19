"""Initialize a new production deployment without copying local user records."""
import os
import runpy

if __name__ == "__main__" and os.getenv("VERCEL_ENV") == "production":
    if not os.getenv("DATABASE_URL") or not os.getenv("SECRET_KEY"):
        raise SystemExit("Set DATABASE_URL and SECRET_KEY in Vercel before deploying.")
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")
    import django
    django.setup()
    from django.core.management import call_command
    from django.db import transaction
    from core.models import Event

    call_command("migrate", interactive=False)
    if os.getenv("STAGEPASS_SEED") == "1" and not Event.objects.exists():
        with transaction.atomic():
            runpy.run_path("seed.py")
