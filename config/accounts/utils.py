import datetime
import random

from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from .models import EmailOTP


def create_otp_code(user):
    numbers = [i for i in range(10)]
    code = []
    for _ in range(6):
        num = random.choice(numbers)
        code.append(num)
    email_otp = EmailOTP.objects.create(
        user=user,
        code="".join(str(i) for i in code),
        expires_at=timezone.now() + datetime.timedelta(minutes=10),
    )
    return email_otp


def send_otp_email(user, otp):
    subject = "Your account verification email"
    message = f"Your OTP code is {otp.code}"
    email_from = settings.DEFAULT_FROM_EMAIL
    send_mail(subject, message, email_from, [user.email])
    return True
