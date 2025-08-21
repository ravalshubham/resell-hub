from django.contrib.auth import get_user_model, authenticate, login as django_login, logout as django_logout
from django.views.decorators.csrf import ensure_csrf_cookie
from django.middleware.csrf import get_token
from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework import status

from .models import Profile


@api_view(['POST'])
@permission_classes([AllowAny])
@parser_classes([MultiPartParser, FormParser])
def signup(request):
	"""Create a new user and optional profile avatar.

	Accepts multipart/form-data with fields:
	  - username, email, password, first_name, last_name (optional)
	  - profile_image (file, optional)
	"""
	User = get_user_model()
	data = request.data
	username = (data.get('username') or '').strip()
	email = (data.get('email') or '').strip()
	password = data.get('password')
	first_name = data.get('first_name') or ''
	last_name = data.get('last_name') or ''

	if not username or not email or not password:
		return Response({'detail': 'username, email and password are required.'}, status=status.HTTP_400_BAD_REQUEST)

	if User.objects.filter(username__iexact=username).exists():
		return Response({'username': 'A user with that username already exists.'}, status=status.HTTP_400_BAD_REQUEST)
	if User.objects.filter(email__iexact=email).exists():
		return Response({'email': 'A user with that email already exists.'}, status=status.HTTP_400_BAD_REQUEST)

	user = User.objects.create_user(username=username, email=email)
	user.set_password(password)
	user.first_name = first_name
	user.last_name = last_name
	user.save()

	# create profile and save avatar if provided
	profile = Profile.objects.create(user=user, full_name=f"{first_name} {last_name}".strip(), address=(data.get('address') or '').strip())
	avatar = request.FILES.get('profile_image') or request.FILES.get('profileImage')
	if avatar:
		profile.avatar = avatar
		profile.save()

	# Log the user in immediately after signup to create a session for SPA users
	django_login(request, user)
	return Response({'detail': 'Account created'}, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
	"""Authenticate user and create a session cookie. Accepts JSON with email/username and password."""
	User = get_user_model()
	data = request.data
	identifier = (data.get('email') or data.get('username') or '').strip()
	password = data.get('password')

	if not identifier or not password:
		return Response({'detail': 'Missing credentials'}, status=status.HTTP_400_BAD_REQUEST)

	# try to find by email first
	user_obj = None
	if '@' in identifier:
		user_obj = User.objects.filter(email__iexact=identifier).first()
	if not user_obj:
		user_obj = User.objects.filter(username__iexact=identifier).first()

	if not user_obj:
		return Response({'detail': 'Invalid credentials'}, status=status.HTTP_400_BAD_REQUEST)

	user = authenticate(request, username=user_obj.username, password=password)
	if user is None:
		return Response({'detail': 'Invalid credentials'}, status=status.HTTP_400_BAD_REQUEST)

	django_login(request, user)
	return Response({'detail': 'Logged in'}, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
	django_logout(request)
	return Response({'detail': 'Logged out'}, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([AllowAny])
def me(request):
	"""Return the current user's public profile if authenticated.

	For unauthenticated requests we return HTTP 200 with null body so
	single-page apps can call this endpoint without receiving a 403.
	"""
	user = request.user
	if not user or not user.is_authenticated:
		# Return null / empty so frontends can treat this as "not logged in"
		return Response(None)

	profile = None
	try:
		profile = user.profile
	except Exception:
		profile = None

	data = {
		'username': user.username,
		'email': user.email,
		'first_name': user.first_name,
		'last_name': user.last_name,
		'avatar': request.build_absolute_uri(profile.avatar.url) if profile and profile.avatar else None,
	}
	return Response(data)


@api_view(['POST', 'PATCH'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def update_profile(request):
	"""Update the authenticated user's profile (first_name, last_name, address, avatar)."""
	user = request.user
	data = request.data
	first_name = data.get('first_name')
	last_name = data.get('last_name')
	address = data.get('address')
	# update basic fields
	if first_name is not None:
		user.first_name = first_name
	if last_name is not None:
		user.last_name = last_name
	user.save()
	# update profile
	profile = None
	try:
		profile = user.profile
	except Exception:
		profile = None
	if profile is None:
		profile = Profile.objects.create(user=user)
	if address is not None:
		profile.address = address
	# avatar file
	avatar = request.FILES.get('profile_image') or request.FILES.get('avatar')
	if avatar:
		profile.avatar = avatar
	profile.save()
	return Response({'detail': 'Profile updated'})


@ensure_csrf_cookie
@api_view(['GET'])
@permission_classes([AllowAny])
def csrf(request):
	"""Ensure a CSRF cookie is set for the client (call this before POSTing)."""
	# return the token in the response body so cross-origin frontends can use it
	token = get_token(request)
	return Response({'detail': 'CSRF cookie set', 'csrftoken': token})
