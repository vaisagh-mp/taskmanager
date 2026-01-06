from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth import get_user_model

from core.models import Organization

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    organization_id = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = (
            "username",
            "email",
            "password",
            "role",
            "phone",
            "organization_id",
        )

    def validate_role(self, value):
        if value not in ["admin", "member"]:
            raise serializers.ValidationError("Invalid role")
        return value

    def create(self, validated_data):
        org_id = validated_data.pop("organization_id")
        password = validated_data.pop("password")

        organization = Organization.objects.get(organization_id=org_id)

        user = User(
            organization=organization,
            **validated_data
        )
        user.set_password(password)
        user.save()

        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(
            username=attrs.get("username"),
            password=attrs.get("password")
        )

        if not user:
            raise serializers.ValidationError("Invalid username or password")

        if not user.is_active:
            raise serializers.ValidationError("User account is inactive")

        attrs["user"] = user
        return attrs