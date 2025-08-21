from django.urls import path
from .views import (
    ProductListCreateAPIView,
    ProductRetrieveUpdateDestroyAPIView,
    ProductImageUploadAPIView,
    ProductImageRetrieveDestroyAPIView,
    WishlistListCreateAPIView,
    WishlistRetrieveDestroyAPIView,
    CartListCreateAPIView,
)

urlpatterns = [
    path('', ProductListCreateAPIView.as_view(), name='product-list'),
    path('<int:pk>/', ProductRetrieveUpdateDestroyAPIView.as_view(), name='product-detail'),
    path('images/upload/', ProductImageUploadAPIView.as_view(), name='product-image-upload'),
    path('images/<int:pk>/', ProductImageRetrieveDestroyAPIView.as_view(), name='product-image-detail'),
    path('wishlist/', WishlistListCreateAPIView.as_view(), name='wishlist'),
    path('wishlist/<int:pk>/', WishlistRetrieveDestroyAPIView.as_view(), name='wishlist-detail'),
    path('cart/', CartListCreateAPIView.as_view(), name='cart'),
]
