from django.urls import path
from django.views.generic import RedirectView

from . import views

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="dashboard", permanent=False)),
    path("login/", views.user_login, name="login"),
    path("logout/", views.user_logout, name="logout"),
    path("register/", views.register, name="register"),  # Challenge B
    path("dashboard/", views.dashboard, name="dashboard"),  # Challenge C
    path("profile/", views.profile, name="profile"),  # Challenge A
    path("lecturer/", views.lecturer_dashboard, name="lecturer_dashboard"),
    path("admin-controls/", views.admin_controls, name="admin_controls"),
]
