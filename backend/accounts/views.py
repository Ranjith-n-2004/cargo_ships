from uuid import uuid4
from django.contrib.auth import authenticate
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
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

COOKIE = "gfms_refresh"
COOKIE_PATH = "/api/auth/"


def session_response(request, user, status=200):
    refresh = RefreshToken.for_user(user)
    refresh["sid"] = uuid4().hex
    response = Response({"token": str(refresh.access_token), "user": profile_payload(user)}, status=status)
    response.set_cookie(COOKIE, str(refresh), path=COOKIE_PATH, httponly=True,
                        secure=request.is_secure(), samesite="Strict")
    response["Cache-Control"] = "no-store"
    return response


class RefreshView(APIView):
    authentication_classes = ()
    permission_classes = (AllowAny,)

    def post(self, request):
        raw = request.COOKIES.get(COOKIE)
        try:
            # Require the same login in both the tab and the HTTP-only cookie.
            if raw and request.data.get("sid") and RefreshToken(raw).get("sid") == request.data["sid"]:
                serializer = TokenRefreshSerializer(data={"refresh": raw})
                serializer.is_valid(raise_exception=True)
                return Response({"token": serializer.validated_data["access"]},
                                headers={"Cache-Control": "no-store"})
        except TokenError:
            pass
        return Response({"detail": "Sign in again."}, status=401)


class LoginView(APIView):
    authentication_classes = ()  # A stale bearer token must not block fresh credentials.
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
        return session_response(request, user)

class RegisterView(APIView):
    authentication_classes = ()  # A stale bearer token must not block fresh credentials.
    permission_classes = (AllowAny,)
    throttle_classes = (AnonRateThrottle,)
    def post(self, request):
        serializer = RegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return session_response(request, user, status=201)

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
    authentication_classes = ()
    permission_classes = (AllowAny,)
    def post(self, request):
        raw = request.COOKIES.get(COOKIE)
        try:
            if raw and RefreshToken(raw).get("sid") != request.data.get("sid"):
                return Response(status=403)
        except TokenError:
            pass
        response = Response(status=204)
        response.delete_cookie(COOKIE, path=COOKIE_PATH, samesite="Strict")
        return response
