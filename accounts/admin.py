from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """Show the extra fields in the Django Admin 'Custom users' table."""

    list_display = (
        "username",
        "email",
        "student_id",
        "faculty",
        "is_staff",
        "is_superuser",
    )
    list_filter = UserAdmin.list_filter + ("groups",)
    search_fields = ("username", "email", "student_id", "faculty")

    fieldsets = UserAdmin.fieldsets + (
        ("Student information", {"fields": ("student_id", "faculty")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Student information", {"fields": ("student_id", "faculty")}),
    )
