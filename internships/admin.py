from django.contrib import admin

from .models import InternshipRequest


@admin.register(InternshipRequest)
class InternshipRequestAdmin(admin.ModelAdmin):
    """Admin manages all records (Challenge D success criteria)."""

    list_display = (
        "company_name",
        "position",
        "student",
        "status",
        "created_at",
        "reviewed_by",
    )
    list_filter = ("status",)
    search_fields = ("company_name", "position", "student__username")
