
import uuid
import qrcode

from io import BytesIO
from django.core.files.base import ContentFile
from django.conf import settings
from django.db import models


class LostItem(models.Model):

    reported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="lost_reports"
    )

    item_name = models.CharField(max_length=120)
    category = models.CharField(max_length=80)
    description = models.TextField()
    lost_location = models.CharField(max_length=160)
    lost_date = models.DateField()

    created_at = models.DateTimeField(auto_now_add=True)

    status = models.CharField(max_length=20, default="reported")

    def __str__(self):
        return f"{self.item_name} - {self.reported_by.username}"


class FoundItem(models.Model):

    qr_token = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    item_name = models.CharField(max_length=120)
    category = models.CharField(max_length=80)
    description = models.TextField()
    found_location = models.CharField(max_length=160)
    found_date = models.DateField()

    photo = models.ImageField(
        upload_to="found_items/",
        blank=True,
        null=True
    )

    registered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="registered_found_items"
    )

    status = models.CharField(
        max_length=20,
        choices=[
            ("available", "Available"),
            ("claimed", "Claimed")
        ],
        default="available"
    )

    qr_code = models.ImageField(
        upload_to="qr_codes/",
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):

        super().save(*args, **kwargs)

        # Generate QR Code only if it does not already exist
        if not self.qr_code:

            from django.urls import reverse

            # Mobile accessible website URL
            base_url = settings.SITE_BASE_URL.rstrip("/")

            url = base_url + reverse(
                "item_claims",
                args=[self.qr_token]
            )

            # Generate QR image
            image = qrcode.make(url)

            buffer = BytesIO()
            image.save(buffer, format="PNG")

            self.qr_code.save(
                f"found-{self.pk}.png",
                ContentFile(buffer.getvalue()),
                save=False
            )

            super().save(update_fields=["qr_code"])

    def __str__(self):
        return self.item_name


class Notification(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications"
    )

    message = models.CharField(max_length=255)

    url = models.CharField(max_length=255, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    is_read = models.BooleanField(default=False)

    def __str__(self):
        return self.message
