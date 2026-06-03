from django.urls import path

from . import views

app_name = "ai_classifier"

urlpatterns = [
    path("classify/", views.classify_api, name="classify"),
    path("console/", views.ai_console, name="console"),
    path("train/", views.train_view, name="train"),
]
