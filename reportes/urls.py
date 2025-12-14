from django.urls import path
from . import views

app_name = "reportes"

urlpatterns = [
    path("", views.filtros_reportes, name="filtros_reportes"),
    path("resultados/", views.resultados_reportes, name="resultados_reportes"),
    path("resultados/todos/", views.resultados_todos, name="resultados_todos"),

    # PDFs
    path("pdf/desempeno/", views.reporte_modelos_metrica_pdf, name="reporte_modelos_metrica_pdf"),
    path("pdf/comparativo/", views.reporte_promedio_arquitecturas_pdf, name="reporte_promedio_arquitecturas_pdf"),
    path("pdf/modelo/<int:modelo_id>/", views.reporte_detalle_modelo_pdf, name="reporte_detalle_modelo_pdf"),
]
