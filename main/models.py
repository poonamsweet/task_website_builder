from django.contrib.auth.models import AbstractUser
from django.db import models



class Role(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name

class PermissionUserRole(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    resource = models.CharField(max_length=255)  # e.g., 'website.create', 'user.list'
    method = models.CharField(max_length=10)      # e.g., "GET", "POST"

    def __str__(self):
        return f"{self.role.name} - {self.resource} - {'method' if self.method else 'Denied'}"

  

class User(AbstractUser):
    email = models.EmailField(unique=True)
    role = models.ForeignKey(Role, on_delete=models.SET_NULL, null=True, blank=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
