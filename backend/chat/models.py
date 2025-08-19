from django.conf import settings
from django.db import models


class Message(models.Model):
	sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_messages')
	recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='received_messages')
	product = models.ForeignKey('products.Product', on_delete=models.CASCADE, null=True, blank=True)
	content = models.TextField()
	timestamp = models.DateTimeField(auto_now_add=True)
	seen = models.BooleanField(default=False)

	def __str__(self):
		return f"{self.sender} -> {self.recipient}: {self.content[:30]}"
