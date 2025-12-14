from django.urls import path
from . import views

app_name = "evaluacion"

urlpatterns = [
    path("nueva/", views.nueva_evaluacion, name="nueva"),
    path("resultados/", views.resultados_evaluacion, name="resultados"),
    path("metricas/", views.metricas_evaluacion, name="metricas"),
    path("list/", views.list, name="list"),  
]