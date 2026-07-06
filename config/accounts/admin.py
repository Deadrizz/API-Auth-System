from django.contrib import admin

from .models import EmailOTP, User


class UserAdmin(admin.ModelAdmin):
    list_display = [
        "email",
        "name",
        "is_email_verified",
        "is_active",
        "is_staff",
        "created_at",
    ]
    search_fields = ["email"]


class EmailOTPAdmin(admin.ModelAdmin):
    list_display = ["user", "code", "is_used", "created_at", "expires_at"]
    search_fields = ["code", "user__email"]


admin.site.register(User, UserAdmin)
admin.site.register(EmailOTP, EmailOTPAdmin)
