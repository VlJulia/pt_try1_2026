from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
import os


User = get_user_model()


class Command(BaseCommand):

    def handle(self, *args, **options):
        if not User.objects.filter(name="Mark").exists():
            User.objects.create_user(
                name="Mark",
                username=os.getenv("USER_EMAIL"),
                password=os.getenv("USER_PASS"),
                role="QA",
                is_admin=False
            )

        if not User.objects.filter(name="Admin").exists():
            User.objects.create_user( 
                name="Admin",
                username= os.getenv("ADMIN_EMAIL"),
                password= os.getenv("ADMIN_PASS"),
                role="admin",
                is_admin=True
            )
