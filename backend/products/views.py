from rest_framework import generics, permissions
from .models import Product
from .serializers import ProductSerializer


from rest_framework.exceptions import PermissionDenied
from .models import ProductImage, Wishlist, CartItem
from .serializers import ProductImageCreateSerializer, WishlistSerializer, CartItemSerializer

class ProductListCreateAPIView(generics.ListCreateAPIView):
	serializer_class = ProductSerializer
	permission_classes = [permissions.IsAuthenticatedOrReadOnly]

	def get_queryset(self):
		"""Return products. If the query param `mine` is truthy, return only products
		belonging to the requesting user. If unauthenticated and `mine` is set,
		return an empty queryset."""
		qs = Product.objects.all().order_by('-created_at')
		mine = self.request.query_params.get('mine')
		if mine in ('1', 'true', 'True'):
			if not self.request.user or not self.request.user.is_authenticated:
				return Product.objects.none()
			return Product.objects.filter(seller=self.request.user).order_by('-created_at')
		return qs

	def perform_create(self, serializer):
		serializer.save(seller=self.request.user)



class ProductRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
	queryset = Product.objects.all()
	serializer_class = ProductSerializer
	permission_classes = [permissions.IsAuthenticatedOrReadOnly]

	def perform_update(self, serializer):
		# only seller may update
		if serializer.instance.seller != self.request.user:
			raise PermissionDenied('You do not have permission to edit this product')
		serializer.save()

	def perform_destroy(self, instance):
		# Allow authenticated users to delete a product (used by frontend as a "purchase" action).
		# Keep update restricted to the seller only; deletion is permitted for any authenticated user.
		if not self.request.user or not self.request.user.is_authenticated:
			raise PermissionDenied('Authentication required to perform this action')
		# NOTE: For a real purchase flow, record the sale and prevent race conditions instead
		instance.delete()


class ProductImageUploadAPIView(generics.CreateAPIView):
	serializer_class = ProductImageCreateSerializer
	permission_classes = [permissions.IsAuthenticated]

	def perform_create(self, serializer):
		product = serializer.validated_data.get('product')
		if product.seller != self.request.user:
			raise PermissionDenied('Only the seller can upload images for this product')
		serializer.save()


class ProductImageRetrieveDestroyAPIView(generics.RetrieveDestroyAPIView):
	"""Retrieve or delete a ProductImage. Only the product's seller may delete an image."""
	queryset = ProductImage.objects.all()
	serializer_class = ProductImageCreateSerializer
	permission_classes = [permissions.IsAuthenticated]

	def perform_destroy(self, instance):
		if instance.product.seller != self.request.user:
			raise PermissionDenied('Only the seller can delete this image')
		instance.delete()


class WishlistListCreateAPIView(generics.ListCreateAPIView):
	serializer_class = WishlistSerializer
	permission_classes = [permissions.IsAuthenticated]

	def get_queryset(self):
		return Wishlist.objects.filter(user=self.request.user).select_related('product')

	def perform_create(self, serializer):
		serializer.save(user=self.request.user)


class WishlistRetrieveDestroyAPIView(generics.RetrieveDestroyAPIView):
	"""Retrieve or delete a Wishlist item. Only the owning user may delete."""
	queryset = Wishlist.objects.all()
	serializer_class = WishlistSerializer
	permission_classes = [permissions.IsAuthenticated]

	def get_object(self):
		obj = super().get_object()
		if obj.user != self.request.user:
			raise PermissionDenied('Not allowed')
		return obj

	def perform_destroy(self, instance):
		if instance.user != self.request.user:
			raise PermissionDenied('Not allowed')
		instance.delete()


class CartListCreateAPIView(generics.ListCreateAPIView):
	serializer_class = CartItemSerializer
	permission_classes = [permissions.IsAuthenticated]

	def get_queryset(self):
		return CartItem.objects.filter(user=self.request.user).select_related('product')

	def perform_create(self, serializer):
		serializer.save(user=self.request.user)
