from django.urls import path

from . import views

app_name = "technicians"

urlpatterns = [
    path("", views.technician_list, name="list"),
    path("<int:pk>/edit/", views.technician_edit, name="edit"),
    path("promote/<int:user_id>/", views.technician_promote, name="promote"),
]
