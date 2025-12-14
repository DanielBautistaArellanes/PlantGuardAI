from django.urls import path
from . import views

app_name = 'entrenamiento'

urlpatterns = [
    path('', views.lista_entrenamiento, name='training_list'),
    path('nuevo/', views.nuevo_entrenamiento, name='training_create'),
    path('<int:pk>/', views.resultados_entrenamiento, name='resultados_entrenamiento'),
]