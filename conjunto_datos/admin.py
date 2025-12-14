

from django.contrib import admin
from .models import Dataset

@admin.register(Dataset)
class DatasetAdmin(admin.ModelAdmin):
    list_display = ('id_Dataset', 'dataset', 'cultivo', 'numImgTotal', 'numClases')
    search_fields = ('dataset', 'cultivo__cultivo', 'ruta')
    list_filter = ('cultivo',)
    ordering = ('id_Dataset',)
