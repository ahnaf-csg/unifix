"""URL names for the console namespace (docs/05 §4)."""

from django.urls import path

from . import views

app_name = "console"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("complaints/", views.queue, name="queue"),
    path("complaints/<str:tracking_id>/", views.complaint_detail, name="complaint_detail"),
    path("complaints/<str:tracking_id>/files/<int:pk>/", views.attachment, name="attachment"),
    path("complaints/<str:tracking_id>/<slug:action>/", views.complaint_action, name="complaint_action"),
    # Sprint 4: student records and user accounts (C-12).
    path("students/", views.student_list, name="student_list"),
    path("students/<int:pk>/", views.student_detail, name="student_detail"),
    # Sprint 5: reports (C-14, SA-01).
    path("reports/", views.reports, name="reports"),
    path("users/", views.user_list, name="user_list"),
    path("users/new/", views.user_create, name="user_create"),
    path("users/<int:pk>/edit/", views.user_edit, name="user_edit"),
    path("users/<int:pk>/<slug:state_action>/", views.user_state, name="user_state"),
]
