
import os

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model


class Command(BaseCommand):
    help = "Réinitialiser le compte administrateur BARA"

    def handle(self, *args, **options):
        User = get_user_model()

        password = os.environ.get("DJANGO_ADMIN_RESET_PASSWORD")

        if not password:
            raise CommandError(
                "La variable DJANGO_ADMIN_RESET_PASSWORD est absente."
            )

        if len(password) < 12:
            raise CommandError(
                "Le mot de passe doit contenir au moins 12 caractères."
            )

        user, created = User.objects.get_or_create(
            username="BARA"
        )

        user.set_password(password)
        user.is_staff = True
        user.is_superuser = True
        user.is_active = True
        user.save()

        self.stdout.write(
            self.style.SUCCESS(
                "Le compte administrateur BARA est prêt."
            )
        )
