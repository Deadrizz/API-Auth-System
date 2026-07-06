import datetime
import random

from django.contrib.auth import authenticate
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import EmailOTP, User
from .serializer import (
    LoginSerializer,
    RegisterSerializer,
    ResendCodeSerializer,
    UserSerializer,
    VerifyEmailSerializer,
)
from .utils import create_otp_code, send_otp_email

# Create your views here.


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = serializer.save()
        email_otp = create_otp_code(user=user)
        send_otp_email(user, email_otp)
        return Response(
            {
                "message": "User registered successfully. Please verify your email.",
                "otp": email_otp.code,
            },
            status=status.HTTP_201_CREATED,
        )


class VerifyEmailView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = VerifyEmailSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )
        email = serializer.validated_data["email"]
        code = serializer.validated_data["code"]
        user = User.objects.filter(email=email).first()
        if not user:
            return Response(
                {
                    "message": "User isnt registered",
                },
                status=status.HTTP_404_NOT_FOUND,
            )
        email_otp = (
            EmailOTP.objects.filter(user=user, code=code)
            .order_by("-created_at")
            .first()
        )
        if not email_otp:
            return Response(
                {"message": "You dont have OTP code"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if email_otp.is_used is True:
            return Response(
                {"message": "Your OTP code already used"},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        if email_otp.is_expired():
            return Response(
                {"message": "Your OTP code has been expired"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.is_email_verified = True
        email_otp.is_used = True
        user.save()
        email_otp.save()
        return Response(
            {"message": "Your email was successfully verifed"},
            status=status.HTTP_200_OK,
        )


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )
        email = serializer.validated_data["email"]
        password = serializer.validated_data["password"]
        user = User.objects.filter(email=email).first()
        if not user:
            return Response(
                {
                    "message": "User isnt registered",
                },
                status=status.HTTP_404_NOT_FOUND,
            )
        if not user.check_password(password):
            return Response(
                {"message": "Wrong password"}, status=status.HTTP_401_UNAUTHORIZED
            )
        if user.is_email_verified is False:
            return Response(
                {"message": "Email isnt verified"}, status=status.HTTP_401_UNAUTHORIZED
            )
        refresh = RefreshToken.for_user(user)
        access_token = refresh.access_token
        return Response(
            {"refresh": str(refresh), "access token": str(access_token)},
            status=status.HTTP_200_OK,
        )


class MeViewAPI(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UserSerializer

    def get(self, request):
        user = request.user
        serializer = self.serializer_class(user)
        return Response(serializer.data, status=status.HTTP_200_OK)


class ResendCodeView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ResendCodeSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )
        email = serializer.validated_data["email"]
        user = User.objects.filter(email=email).first()
        if not user:
            return Response(
                {"message": "User with this email not exists"},
                status=status.HTTP_404_NOT_FOUND,
            )
        if user.is_email_verified:
            return Response(
                {"message": "Email has been alredy verified"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        email_otp = create_otp_code(user=user)
        send_otp_email(user, email_otp)
        return Response(
            {
                "message": "New OTP code was successfully sent on your email",
                "otp": email_otp.code,
            },
            status=status.HTTP_201_CREATED,
        )
