"""
ساخت/به‌روزرسانی سوپر یوزر از متغیرهای محیطی.

چون به Shell/Console رندر دسترسی نیست، ادمین از env ساخته می‌شود:
    DJANGO_SUPERUSER_USERNAME
    DJANGO_SUPERUSER_EMAIL
    DJANGO_SUPERUSER_PASSWORD

اجرای خودکار در build.sh با --no-input، یا دستی:
    python manage.py ensure_superuser
"""
import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "ساخت یا به‌روزرسانی سوپر یوزر از متغیرهای محیطی (idempotent)"

    def add_arguments(self, parser):
        parser.add_argument("--no-input", action="store_true")
        parser.add_argument("--no-password", action="store_true",
                            help="کاربر را بساز ولی رمز را تغییر نده")

    def handle(self, *args, **opts):
        User = get_user_model()
        username = os.environ.get("DJANGO_SUPERUSER_USERNAME", "").strip()
        email = os.environ.get("DJANGO_SUPERUSER_EMAIL", "").strip()
        password = os.environ.get("DJANGO_SUPERUSER_PASSWORD", "")

        if not username:
            self.stdout.write("  DJANGO_SUPERUSER_USERNAME ست نشده — رد شد.")
            return
        if not password and not opts["no_password"]:
            self.stdout.write("  DJANGO_SUPERUSER_PASSWORD ست نشده — رد شد.")
            return

        user, created = User.objects.get_or_create(
            username=username,
            defaults={"email": email or "", "is_staff": True, "is_superuser": True},
        )
        changed = False
        if not user.is_staff:
            user.is_staff = True
            changed = True
        if not user.is_superuser:
            user.is_superuser = True
            changed = True
        if email and user.email != email:
            user.email = email
            changed = True
        if password and not opts["no_password"]:
            user.set_password(password)
            changed = True
        if changed:
            user.save()

        state = "ساخته شد" if created else ("به‌روزرسانی شد" if changed else "بدون تغییر")
        self.stdout.write(self.style.SUCCESS(f"  سوپر یوزر «{username}» {state} ✔"))
