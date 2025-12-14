from django.urls import path
from . import views

app_name = 'conjunto_datos'

urlpatterns = [
    path('', views.listar_datasets, name='dataset_list'),
    path('nuevo/', views.crear_dataset, name='dataset_create'),
    path('<int:pk>/', views.detalle_dataset, name='dataset_detail'),
    path('<int:pk>/editar/', views.editar_dataset, name='dataset_edit'),
    path('<int:pk>/eliminar/', views.eliminar_dataset, name='dataset_delete'),
    path('<int:pk>/imagenes/', views.imagenes_dataset, name='dataset_images'),
]
