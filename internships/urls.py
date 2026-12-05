from django.urls import path

from . import views

urlpatterns = [
    path("new/", views.request_create, name="request_create"),
    path("mine/", views.my_requests, name="my_requests"),
    path("review/", views.review_queue, name="review_queue"),
    path("<int:pk>/decide/", views.request_decide, name="request_decide"),
    path("all/", views.all_requests, name="all_requests"),
]
