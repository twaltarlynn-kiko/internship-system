from django.contrib import messages
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.models import ROLE_ADMIN, ROLE_LECTURER, ROLE_STUDENT
from accounts.permissions import role_required

from .forms import InternshipRequestForm
from .models import InternshipRequest


@role_required(ROLE_STUDENT)
def request_create(request):
    """Students submit a new internship request."""
    if request.method == "POST":
        form = InternshipRequestForm(request.POST)
        if form.is_valid():
            internship = form.save(commit=False)
            internship.student = request.user
            internship.save()
            messages.success(request, "Your internship request was submitted.")
            return redirect("my_requests")
    else:
        form = InternshipRequestForm()
    return render(request, "internships/request_form.html", {"form": form})


@role_required(ROLE_STUDENT)
def my_requests(request):
    """A student sees ONLY their own requests."""
    items = InternshipRequest.objects.filter(student=request.user)
    return render(request, "internships/my_requests.html", {"requests": items})


@role_required(ROLE_LECTURER)
def review_queue(request):
    """Lecturers review pending requests and see recent decisions."""
    pending = InternshipRequest.objects.filter(
        status=InternshipRequest.Status.PENDING
    ).select_related("student")
    decided = (
        InternshipRequest.objects.exclude(status=InternshipRequest.Status.PENDING)
        .select_related("student", "reviewed_by")
        .order_by("-reviewed_at")[:10]
    )
    return render(
        request,
        "internships/review_queue.html",
        {"pending": pending, "decided": decided},
    )


@role_required(ROLE_LECTURER)
@require_POST
def request_decide(request, pk):
    """Approve or reject a pending request (POST only)."""
    action = request.POST.get("action")
    if action not in ("approve", "reject"):
        return HttpResponseBadRequest("Invalid action.")

    internship = get_object_or_404(InternshipRequest, pk=pk)
    if internship.status != InternshipRequest.Status.PENDING:
        messages.warning(request, "This request has already been reviewed.")
        return redirect("review_queue")

    internship.status = (
        InternshipRequest.Status.APPROVED
        if action == "approve"
        else InternshipRequest.Status.REJECTED
    )
    internship.reviewed_by = request.user
    internship.reviewed_at = timezone.now()
    internship.save()
    messages.success(
        request,
        f"Request from {internship.student.username} was "
        f"{internship.get_status_display().lower()}.",
    )
    return redirect("review_queue")


@role_required(ROLE_ADMIN)
def all_requests(request):
    """Admin monitors every internship request."""
    items = InternshipRequest.objects.select_related("student", "reviewed_by")
    return render(request, "internships/all_requests.html", {"requests": items})
