"""URL names for the assistant namespace (docs/05 §4)."""

from django.urls import path

from . import views

app_name = "assistant"

urlpatterns = [
    path("chat/", views.chat, name="chat"),
]
