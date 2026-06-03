from django.urls import path

from . import views

app_name = "tickets"

urlpatterns = [
    path("", views.ticket_list, name="list"),
    path("new/", views.ticket_create, name="create"),
    path("<int:pk>/", views.ticket_detail, name="detail"),
    path("<int:pk>/comment/", views.add_comment, name="add_comment"),
    path("<int:pk>/attachment/", views.add_attachment, name="add_attachment"),
    path("<int:pk>/status/", views.change_status, name="change_status"),
    path("<int:pk>/priority/", views.change_priority, name="change_priority"),
    path("<int:pk>/assign/", views.assign, name="assign"),
    path("<int:pk>/assign-auto/", views.assign_auto, name="assign_auto"),
]
