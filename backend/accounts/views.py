from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from .models import AccountProfile
from .serializers import RegistrationSerializer

def profile_payload(user):
    profile, _ = AccountProfile.objects.get_or_create(user=user)
    return {'id': str(user.id), 'username': user.username, 'email': user.email,
            'fullName': user.get_full_name() or user.username, 'role': 'Admin' if user.is_superuser else 'Operator',
            'organization': profile.organization, 'department': profile.department,
            'lastLogin': user.last_login.isoformat() if user.last_login else None}

class LoginView(APIView):
    permission_classes = (AllowAny,)
    throttle_classes = (AnonRateThrottle,)
    def post(self, request):
        identifier = request.data.get('identifier') or request.data.get('username')
        password = request.data.get('password')
        user = authenticate(username=identifier, password=password)
        if user is None:
            try:
                candidate = User.objects.get(email=identifier)
                user = authenticate(username=candidate.username, password=password)
            except User.DoesNotExist:
                user = None
        if user is None: return Response({'detail':'Invalid credentials.'}, status=401)
        refresh = RefreshToken.for_user(user)
        return Response({'token': str(refresh.access_token), 'user': profile_payload(user)})

class RegisterView(APIView):
    permission_classes = (AllowAny,)
    throttle_classes = (AnonRateThrottle,)
    def post(self, request):
        serializer = RegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({'token': str(refresh.access_token), 'user': profile_payload(user)}, status=201)

class ProfileView(APIView):
    permission_classes=(IsAuthenticated,)
    def get(self, request): return Response(profile_payload(request.user))
    def patch(self, request):
        if 'email' in request.data: self.request.user.email = request.data['email']
        if 'fullName' in request.data:
            parts = str(request.data['fullName']).strip().split(None, 1)
            request.user.first_name = parts[0] if parts else ''
            request.user.last_name = parts[1] if len(parts) > 1 else ''
        request.user.save()
        profile, _ = AccountProfile.objects.get_or_create(user=request.user)
        if 'organization' in request.data: profile.organization = request.data['organization']
        if 'department' in request.data: profile.department = request.data['department']
        profile.save()
        return Response(profile_payload(request.user))

class PasswordView(APIView):
    permission_classes=(IsAuthenticated,)
    def post(self, request):
        if not request.user.check_password(request.data.get('currentPassword','')):
            return Response({'detail':'Current password is incorrect.'}, status=400)
        password=request.data.get('newPassword','')
        if len(password)<8: return Response({'detail':'New password must be at least 8 characters.'}, status=400)
        request.user.set_password(password); request.user.save()
        return Response({'detail':'Password changed.'})

class LogoutView(APIView):
    permission_classes=(IsAuthenticated,)
    def post(self, request): return Response(None, status=200)
