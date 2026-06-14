from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    name = models.CharField(max_length=255)
    role = models.CharField(max_length=255)
    is_admin = models.BooleanField(default=False)
    @property
    def avatar(self):
        initials = ''.join(word[0] for word in self.name.split(' ') if word)
        return initials[:2].upper()
    
