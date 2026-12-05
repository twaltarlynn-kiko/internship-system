from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group

from .models import ROLE_STUDENT, CustomUser


class RegistrationForm(UserCreationForm):
    """Challenge B - registration form with student_id and faculty."""

    email = forms.EmailField(required=True)
    student_id = forms.CharField(max_length=20, required=True, label="Student ID")
    faculty = forms.CharField(max_length=100, required=True)

    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ("username", "email", "student_id", "faculty")

    def clean_student_id(self):
        student_id = self.cleaned_data["student_id"].strip()
        if not student_id.isdigit():
            raise forms.ValidationError("Student ID must contain digits only.")
        if CustomUser.objects.filter(student_id=student_id).exists():
            raise forms.ValidationError("This Student ID is already registered.")
        return student_id

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if CustomUser.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("This email address is already registered.")
        return email

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            # every self-registered account starts as a Student
            group, _ = Group.objects.get_or_create(name=ROLE_STUDENT)
            user.groups.add(group)
        return user
