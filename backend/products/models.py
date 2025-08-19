from django.conf import settings
from django.db import models


class Product(models.Model):
	CATEGORY_CHOICES = [
		('electronics', 'Electronics'),
		('fashion', 'Fashion'),
		('books', 'Books'),
		('furniture', 'Furniture'),
		('vehicles', 'Vehicles'),
		('other', 'Other'),
	]

	CONDITION_CHOICES = [
		('new', 'New'),
		('like_new', 'Like New'),
		('used', 'Used'),
		('refurbished', 'Refurbished'),
	]

	seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='products')
	title = models.CharField(max_length=255)
	description = models.TextField(blank=True)
	price = models.DecimalField(max_digits=10, decimal_places=2)
	category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='other')
	condition = models.CharField(max_length=20, choices=CONDITION_CHOICES, default='used')
	location = models.CharField(max_length=200, blank=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	def __str__(self):
		return f"{self.title} - {self.seller}"


class ProductImage(models.Model):
	product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
	image = models.ImageField(upload_to='product_images/')

	def __str__(self):
		return f"Image for {self.product.title}"


class Wishlist(models.Model):
	user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='wishlist')
	product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='wishlisted_by')
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		unique_together = ('user', 'product')

	def __str__(self):
		return f"{self.user} wishlists {self.product.title}"


class CartItem(models.Model):
	user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='cart_items')
	product = models.ForeignKey(Product, on_delete=models.CASCADE)
	quantity = models.PositiveSmallIntegerField(default=1)
	added_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		unique_together = ('user', 'product')

	def __str__(self):
		return f"{self.quantity} x {self.product.title} for {self.user}"
