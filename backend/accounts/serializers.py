from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from rest_framework import serializers
from .models import AccountProfile

class RegistrationSerializer(serializers.Serializer):
    fullName = serializers.CharField(max_length=150)
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8, trim_whitespace=False)
    confirmPassword = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate_username(self, value):
        value = value.strip()
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError('This username is already registered.')
        return value

    def validate_email(self, value):
        value = value.strip().lower()
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError('An account with this email already exists.')
        return value

    def validate(self, attrs):
        if attrs['password'] != attrs['confirmPassword']:
            raise serializers.ValidationError({'confirmPassword': 'Passwords do not match.'})
        name_parts = attrs['fullName'].strip().split(None, 1)
        candidate = User(
            username=attrs['username'],
            email=attrs['email'],
            first_name=name_parts[0] if name_parts else '',
            last_name=name_parts[1] if len(name_parts) > 1 else '',
        )
        try:
            validate_password(attrs['password'], user=candidate)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({'password': list(exc.messages)}) from exc
        if not attrs['fullName'].strip():
            raise serializers.ValidationError({'fullName': 'Enter your full name.'})
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        full_name = validated_data.pop('fullName').strip().split(None, 1)
        validated_data.pop('confirmPassword')
        password = validated_data.pop('password')
        user = User.objects.create_user(
            password=password,
            first_name=full_name[0] if full_name else '',
            last_name=full_name[1] if len(full_name) > 1 else '',
            is_staff=False,
            is_superuser=False,
            **validated_data,
        )
        AccountProfile.objects.create(user=user)
        return user
