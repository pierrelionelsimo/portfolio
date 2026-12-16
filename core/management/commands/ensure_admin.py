import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = (
        "Crée (ou met à jour) le compte administrateur depuis ADMIN_USERNAME et ADMIN_PASSWORD. "
        "Utile sur Render gratuit, où il n'y a pas de terminal pour lancer createsuperuser."
    )

    def handle(self, *args, **options):
        username = os.environ.get('ADMIN_USERNAME')
        password = os.environ.get('ADMIN_PASSWORD')
        if not username or not password:
            self.stdout.write('ADMIN_USERNAME / ADMIN_PASSWORD absents : rien à faire.')
            return
        user, created = get_user_model().objects.get_or_create(username=username)
        user.is_staff = True
        user.is_superuser = True
        user.set_password(password)
        user.save()
        self.stdout.write(self.style.SUCCESS(f"Compte admin « {username} » {'créé' if created else 'mis à jour'}."))
