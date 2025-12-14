from django.urls import path
from . import views

app_name = 'catalogo'

urlpatterns = [
    # Cultivos (listado y detalle públicos)
    path('cultivos/', views.listar_cultivos, name='cultivo_list'),
    path('cultivos/<int:pk>/', views.detalle_cultivo, name='cultivo_detail'),

    # prote
    path('cultivos/nuevo/', views.crear_cultivo, name='cultivo_create'),
    path('cultivos/<int:pk>/editar/', views.editar_cultivo, name='cultivo_edit'),
    path('cultivos/<int:pk>/eliminar/', views.eliminar_cultivo, name='cultivo_delete'),

  
    path('enfermedades/', views.listar_enfermedades, name='enfermedad_list'),
    path('enfermedades/<int:pk>/', views.detalle_enfermedad, name='enfermedad_detail'),


    path('enfermedades/nuevo/', views.crear_enfermedad, name='enfermedad_create'),
    path('enfermedades/<int:pk>/editar/', views.editar_enfermedad, name='enfermedad_edit'),
    path('enfermedades/<int:pk>/eliminar/', views.eliminar_enfermedad, name='enfermedad_delete'),
]
