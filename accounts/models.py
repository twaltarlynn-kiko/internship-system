from django.contrib.auth.models import AbstractUser
from django.db import models

# System roles (implemented with Django Groups - Part 5)
ROLE_STUDENT = "Student"
ROLE_LECTURER = "Lecturer"
ROLE_ADMIN = "Admin"
ROLE_NAMES = (ROLE_STUDENT, ROLE_LECTURER, ROLE_ADMIN)


class CustomUser(AbstractUser):
    # NOTE: the lab manual suggests max_length=10, but a KBU/DTI student ID
    # has 12 digits (e.g. 240702403770), so the limit is raised to 20.
    student_id = models.CharField(max_length=20, blank=True, null=True)
    faculty = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"{self.username} ({self.get_full_name() or 'User'})"

    @property
    def role(self):
        """Return the user's highest role: Admin > Lecturer > Student."""
        if self.is_superuser:
            return ROLE_ADMIN
        # iterate .all() (not values_list) so prefetch_related() is honoured
        names = {group.name for group in self.groups.all()}
        for role in (ROLE_ADMIN, ROLE_LECTURER, ROLE_STUDENT):
            if role in names:
                return role
        return "No role assigned"
