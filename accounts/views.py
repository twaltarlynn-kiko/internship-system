from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Q
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from internships.models import InternshipRequest

from .forms import RegistrationForm
from .models import (
    ROLE_ADMIN,
    ROLE_LECTURER,
    ROLE_NAMES,
    ROLE_STUDENT,
    CustomUser,
)
from .permissions import role_required


# ---------------------------------------------------------------- Part 4
def user_login(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            next_url = request.GET.get("next", "")
            if next_url and url_has_allowed_host_and_scheme(
                next_url, allowed_hosts={request.get_host()}
            ):
                return redirect(next_url)
            return redirect("dashboard")
        messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, "accounts/login.html", {"form": form})


def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("login")


# ------------------------------------------------- Challenge C (dashboard)
@login_required
def dashboard(request):
    """Role-specific widgets: Student / Lecturer / Admin."""
    user = request.user
    role = user.role
    context = {"role": role}

    if role == ROLE_STUDENT:
        my_requests = InternshipRequest.objects.filter(student=user)
        context["my_requests"] = my_requests[:5]
        context["my_request_total"] = my_requests.count()
    elif role == ROLE_LECTURER:
        pending = InternshipRequest.objects.filter(
            status=InternshipRequest.Status.PENDING
        ).select_related("student")
        context["review_queue"] = pending[:5]
        context["pending_count"] = pending.count()
    elif role == ROLE_ADMIN:
        context["user_count"] = CustomUser.objects.count()
        context["request_count"] = InternshipRequest.objects.count()
        # superusers count as Admin even when not placed in the Admin group
        context["group_counts"] = [
            (name, CustomUser.objects.filter(groups__name=name).count())
            for name in (ROLE_STUDENT, ROLE_LECTURER)
        ] + [
            (
                ROLE_ADMIN,
                CustomUser.objects.filter(
                    Q(groups__name=ROLE_ADMIN) | Q(is_superuser=True)
                )
                .distinct()
                .count(),
            )
        ]
    return render(request, "accounts/dashboard.html", context)


# ------------------------------------------------- Part 5 (RBAC) views
@role_required(ROLE_LECTURER)
def lecturer_dashboard(request):
    """Only Lecturers (and superusers) - everyone else gets 403 Forbidden."""
    pending = InternshipRequest.objects.filter(
        status=InternshipRequest.Status.PENDING
    ).select_related("student")
    return render(
        request,
        "accounts/lecturer_dashboard.html",
        {"pending": pending, "pending_count": pending.count()},
    )


@role_required(ROLE_ADMIN)
def admin_controls(request):
    """Admin 'User Controls' page - lists users with their roles."""
    users = CustomUser.objects.prefetch_related("groups").order_by("username")
    return render(request, "accounts/admin_controls.html", {"users": users})


# ------------------------------------------------------ Challenge A
@login_required
def profile(request):
    return render(request, "accounts/profile.html", {"profile_user": request.user})


# ------------------------------------------------------ Challenge B
def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(
                request, f"Account '{user.username}' created. You can log in now."
            )
            return redirect("login")
    else:
        form = RegistrationForm()
    return render(request, "accounts/register.html", {"form": form})
