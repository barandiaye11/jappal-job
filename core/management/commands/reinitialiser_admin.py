from getpass import getpass

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model


class Command(BaseCommand):
    help = "Réinitialiser le compte administrateur BARA"

    def handle(self, *args, **options):
        User = get_user_model()

        password = getpass("Nouveau mot de passe : ")
        confirmation = getpass("Confirme le mot de passe : ")

        if not password:
            raise CommandError("Le mot de passe ne peut pas être vide.")

        if password != confirmation:
            raise CommandError("Les deux mots de passe ne correspondent pas.")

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