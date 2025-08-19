from django.conf import settings
from django.db import models


class Profile(models.Model):
	user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
	full_name = models.CharField(max_length=150, blank=True)
	location = models.CharField(max_length=200, blank=True)
	address = models.TextField(blank=True)
	avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)

	def __str__(self):
		return self.full_name or self.user.username
