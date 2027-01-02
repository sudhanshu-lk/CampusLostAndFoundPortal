
import os

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model


class Command(BaseCommand):
    help = "Create or configure Render admin account"

    def handle(self, *args, **kwargs):
        User = get_user_model()

        username = os.environ.get("ADMIN_USERNAME")
        password = os.environ.get("ADMIN_PASSWORD")
        email = os.environ.get("ADMIN_EMAIL", "")

        if not username or not password:
            raise CommandError(
                "ADMIN_USERNAME and ADMIN_PASSWORD are required"
            )

        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                "email": email,
                "role": "admin",
                "is_staff": True,
                "is_superuser": True,
                "is_active": True,
            }
        )

        user.email = email
        user.role = "admin"
        user.is_staff = True
        user.is_superuser = True
        user.is_active = True

        # Always configure password from Render Environment Variables
        user.set_password(password)

        user.save()

        self.stdout.write(
            self.style.SUCCESS(
                "Render admin account is ready."
            )
        )
