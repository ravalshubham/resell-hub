from django.contrib import admin
from .models import Product, ProductImage, Wishlist, CartItem


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
	list_display = ('id', 'title', 'seller', 'price', 'category', 'created_at')
	search_fields = ('title', 'description')


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
	list_display = ('id', 'product')


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
	list_display = ('id', 'user', 'product', 'created_at')


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
	list_display = ('id', 'user', 'product', 'quantity', 'added_at')
