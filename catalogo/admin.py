from django.contrib import admin
from .models import Cultivo, Enfermedad

@admin.register(Cultivo)
class CultivoAdmin(admin.ModelAdmin):
    list_display = ('id_Cultivo', 'cultivo', 'descripcion',  'cuidados')
    search_fields = ('cultivo', 'descripcion',  'cuidados')
    ordering = ('id_Cultivo',)

@admin.register(Enfermedad)
class EnfermedadAdmin(admin.ModelAdmin):
    list_display = ('id_Enfermedad', 'enfermedad', 'cultivo', 'tratamiento')
    search_fields = ('enfermedad', 'descripcion', 'tratamiento', 'cultivo__cultivo')
    list_filter = ('cultivo',)
    ordering = ('id_Enfermedad',)

