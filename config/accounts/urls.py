from django.contrib import admin
from django.urls import include, path

from .views import LoginView, MeViewAPI, RegisterView, ResendCodeView, VerifyEmailView

urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="register-api"),
    path("auth/verify-email/", VerifyEmailView.as_view(), name="verify-email-api"),
    path("auth/login/", LoginView.as_view(), name="login-api"),
    path("auth/me/", MeViewAPI.as_view(), name="me-view-api"),
    path("auth/resend-otp-code/", ResendCodeView.as_view(), name="resend-otp-code-api"),
]
