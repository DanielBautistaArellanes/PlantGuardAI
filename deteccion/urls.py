from django.urls import path
from . import views

app_name = "deteccion"

urlpatterns = [
    path("", views.deteccion_view, name="subir"),
]
