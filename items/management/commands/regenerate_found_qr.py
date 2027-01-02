
from django.core.management.base import BaseCommand
from items.models import FoundItem


class Command(BaseCommand):
    help = "Regenerate QR codes for all found items"

    def handle(self, *args, **kwargs):
        items = FoundItem.objects.all()

        for item in items:
            item.qr_code = ""
            item.save()

            self.stdout.write(
                self.style.SUCCESS(
                    f"QR generated for: {item.item_name}"
                )
            )

        self.stdout.write(
            self.style.SUCCESS("All QR codes regenerated successfully.")
        )
