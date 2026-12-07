from django.db import models
from django.contrib.auth.models import AbstractUser


class CustomUser(AbstractUser):
    api_user = models.CharField(max_length=100)
    api_password = models.CharField(max_length=300)
    search_allowed = models.BooleanField(default=True)

    def __str__(self):
        return self.username

