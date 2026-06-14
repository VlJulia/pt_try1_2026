from django.core.management.base import BaseCommand
import os
from fifth_pt_config.settings import MEDIA_ROOT


class Command(BaseCommand):
    def handle(self, *args, **options):
        file_path = os.path.join(MEDIA_ROOT, 'secret-documents/secret.txt')
        zip_password = os.getenv("ZIP_PASSWORD")
        with open(file_path, 'w') as secret_file:
            secret_file.write(f'Код от архива {zip_password} \n')
