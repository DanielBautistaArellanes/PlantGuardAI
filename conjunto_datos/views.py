from django.shortcuts import render

import os
from django.conf import settings
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Dataset
from .forms import DatasetForm
from .utils import destino_extraccion, extraer_zip, listar_imagenes_directorio

# ============ LISTAR / DETALLE ============

def listar_datasets(request):
    """
    Lista todos los datasets (público).
    """
    q = request.GET.get('q', '').strip()
    qs = Dataset.objects.select_related('cultivo').all().order_by('id_Dataset')
    if q:
        qs = qs.filter(
            Q(dataset__icontains=q) |
            Q(cultivo__cultivo__icontains=q) |
            Q(ruta__icontains=q)
        )
    return render(request, 'conjunto_datos/list.html', {'datasets': qs, 'q': q})


def detalle_dataset(request, pk):
    """
    Muestra SOLO los detalles del dataset.
    Ya no muestra carpetas ni imágenes.
    """
    ds = get_object_or_404(Dataset.objects.select_related('cultivo'), pk=pk)
    return render(request, 'conjunto_datos/detail.html', {'ds': ds})

# ============ CREAR / EDITAR ============

def crear_dataset(request):
    """
    Crea un dataset:
      - Guarda ZIP en MEDIA/datasets/
      - Extrae a MEDIA/datasets/ds_<id>/
    """
    if request.method == 'POST':
        form = DatasetForm(request.POST, request.FILES)
        if form.is_valid():
            ds = form.save()
            zip_abs = os.path.join(settings.MEDIA_ROOT, ds.ruta.name)
            destino = destino_extraccion(ds.id_Dataset)
            encontrados = extraer_zip(zip_abs, destino)

            if ds.numImgTotal and encontrados and ds.numImgTotal != encontrados:
                messages.warning(request, f"Se extrajeron {encontrados} imágenes, pero el total indicado fue {ds.numImgTotal}.")

            messages.success(request, "Dataset creado y ZIP extraído correctamente.")
            return redirect('conjunto_datos:dataset_list')
    else:
        form = DatasetForm()
    return render(request, 'conjunto_datos/form.html', {'form': form, 'modo': 'crear'})


def editar_dataset(request, pk):
    """
    Edita metadatos o reemplaza ZIP (re-extrae al cambiarlo).
    """
    ds = get_object_or_404(Dataset, pk=pk)
    if request.method == 'POST':
        form = DatasetForm(request.POST, request.FILES, instance=ds)
        if form.is_valid():
            ds = form.save()
            if 'ruta' in form.changed_data and ds.ruta:
                zip_abs = os.path.join(settings.MEDIA_ROOT, ds.ruta.name)
                destino = destino_extraccion(ds.id_Dataset)
                encontrados = extraer_zip(zip_abs, destino)
                messages.info(request, f"ZIP reemplazado. Imágenes extraídas: {encontrados}.")
            messages.success(request, "Dataset actualizado correctamente.")
            return redirect('conjunto_datos:dataset_list')
    else:
        form = DatasetForm(instance=ds)
    return render(request, 'conjunto_datos/form.html', {'form': form, 'modo': 'editar'})


# ============ ELIMINAR (POST) ============

@require_POST
def eliminar_dataset(request, pk):
    """
    Borra el dataset por POST (sin plantilla de confirmación).
    """
    ds = get_object_or_404(Dataset, pk=pk)
    nombre = ds.dataset
    ds.delete()
    messages.success(request, f"Dataset «{nombre}» eliminado correctamente.")
    return redirect('conjunto_datos:dataset_list')



import os
from django.conf import settings
from django.shortcuts import get_object_or_404, render
from .models import Dataset
from .utils import destino_extraccion


def imagenes_dataset(request, pk):
    ds = get_object_or_404(Dataset, pk=pk)
    destino = destino_extraccion(ds.id_Dataset)

    carpeta = request.GET.get("carpeta", "").strip()

    # Ruta absoluta del folder actual
    ruta_actual = os.path.join(destino, carpeta) if carpeta else destino

    # Si la ruta no existe → mostrar vacío
    if not os.path.isdir(ruta_actual):
        return render(request, "conjunto_datos/images.html", {
            "ds": ds,
            "carpetas": None,
            "imagenes": None,
            "carpeta": carpeta,
            "total": 0
        })

    # ===============================
    # 1) DETECTAR SUBCARPETAS
    # ===============================
    carpetas = []
    for nombre in sorted(os.listdir(ruta_actual)):
        ruta = os.path.join(ruta_actual, nombre)
        if os.path.isdir(ruta):
            # Conservamos subruta relativa
            ruta_rel = f"{carpeta}/{nombre}".strip("/")
            carpetas.append(ruta_rel)

    # Si hay carpetas → mostrar solo carpetas
    if len(carpetas) > 0:
        return render(request, "conjunto_datos/images.html", {
            "ds": ds,
            "carpetas": carpetas,
            "imagenes": None,
            "carpeta": carpeta,
            "total": None
        })

    # ===============================
    # 2) MOSTRAR IMÁGENES (Carpeta final)
    # ===============================
    imagenes = []
    for nombre in sorted(os.listdir(ruta_actual)):
        ruta_file = os.path.join(ruta_actual, nombre)
        if os.path.isfile(ruta_file):

            # Construimos la URL pública real
            if carpeta:
                ruta_web = f"{settings.MEDIA_URL}datasets/ds_{ds.id_Dataset}/{carpeta}/{nombre}"
            else:
                ruta_web = f"{settings.MEDIA_URL}datasets/ds_{ds.id_Dataset}/{nombre}"

            imagenes.append(ruta_web.replace("\\", "/"))

    total = len(imagenes)

    return render(request, "conjunto_datos/images.html", {
        "ds": ds,
        "carpetas": None,
        "imagenes": imagenes,
        "carpeta": carpeta,
        "total": total
    })
