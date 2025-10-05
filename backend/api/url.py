from django.urls import path
from django.contrib import admin
from django.urls import path, include

from . import views

urlpatterns = [
    path("request/", views.create_request),
    path("status/<str:confirmation_id>/", views.get_status),
    path("update/", views.robot_update),
    path("admin/", admin.site.urls),
    path("api/", include("api.urls")),
]
