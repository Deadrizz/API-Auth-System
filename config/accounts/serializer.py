from rest_framework import serializers

from .models import EmailOTP, User


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["name", "email", "password"]

    def create(self, validated_data):
        email = validated_data["email"]
        name = validated_data["name"]
        user = User.objects.create_user(
            email=email, name=name, password=validated_data["password"]
        )
        return user


class VerifyEmailSerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.CharField(max_length=6, min_length=6)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class UserSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = ["id", "email", "name", "is_email_verified"]
        read_only_fields = ["id", "email", "name", "is_email_verified"]


class ResendCodeSerializer(serializers.Serializer):
    email = serializers.EmailField()
