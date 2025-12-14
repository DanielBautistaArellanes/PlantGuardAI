from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.db.models import Q
from .models import Cultivo, Enfermedad
from .forms import CultivoForm, EnfermedadForm


# =========================
#  CULTIVOS
# =========================

def listar_cultivos(request):
    """
    Lista todos los cultivos (sin login y sin paginación).
    """
    q = request.GET.get('q', '').strip()
    cultivos = Cultivo.objects.all().order_by('id_Cultivo')

    if q:
        cultivos = cultivos.filter(
            Q(cultivo__icontains=q) |
            Q(descripcion__icontains=q) |
            Q(enfermedades__icontains=q)
        )

    return render(request, 'catalogo/cultivo_list.html', {'cultivos': cultivos, 'q': q})


def detalle_cultivo(request, pk):
    cultivo = get_object_or_404(Cultivo, pk=pk)
    return render(request, 'catalogo/cultivo_detail.html', {'cultivo': cultivo})



# ---------------------------------------------------------------
# Función: crear_cultivo
# Descripción:
#   Permite registrar un nuevo cultivo en el sistema mediante un
#   formulario, validando los datos enviados y almacenando el registro.
# Entradas:
#   request -> Solicitud HTTP con los datos del formulario (POST o GET).
# Salidas:
#   HttpResponse -> Renderiza el formulario o redirige a la lista de cultivos.
# ---------------------------------------------------------------

def crear_cultivo(request):
    if request.method == 'POST':
        form = CultivoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Cultivo creado correctamente.")
            return redirect('catalogo:cultivo_list')
    else:
        form = CultivoForm()
    return render(request, 'catalogo/cultivo_form.html', {'form': form, 'modo': 'crear'})

# ---------------------------------------------------------------
# Función: editar_cultivo
# Descripción:
#   Permite modificar la información de un cultivo existente mediante
#   un formulario precargado con sus datos actuales.
# Entradas:
#   request -> Solicitud HTTP con la información enviada.
#   pk -> Identificador del cultivo a editar.
# Salidas:
#   HttpResponse -> Renderiza el formulario o redirige al detalle del cultivo.
# ---------------------------------------------------------------

def editar_cultivo(request, pk):
    cultivo = get_object_or_404(Cultivo, pk=pk)
    if request.method == 'POST':
        form = CultivoForm(request.POST, instance=cultivo)
        if form.is_valid():
            form.save()
            messages.success(request, "Cultivo actualizado correctamente.")
            return redirect('catalogo:cultivo_detail', pk=cultivo.pk)
    else:
        form = CultivoForm(instance=cultivo)
    return render(request, 'catalogo/cultivo_form.html', {'form': form, 'modo': 'editar'})



def eliminar_cultivo(request, pk):
  
    obj = get_object_or_404(Cultivo, pk=pk)
    nombre = obj.cultivo
    obj.delete()
    messages.success(request, f"Cultivo «{nombre}» eliminado correctamente.")
    return redirect('catalogo:cultivo_list')


# =========================
#  ENFERMEDADES
# =========================


def listar_enfermedades(request):
    """
    Lista todas las enfermedades (sin login y sin paginación).
    """
    q = request.GET.get('q', '').strip()
    enfermedades = Enfermedad.objects.select_related('cultivo').all().order_by('id_Enfermedad')

    if q:
        enfermedades = enfermedades.filter(
            Q(enfermedad__icontains=q) |
            Q(descripcion__icontains=q) |
            Q(tratamiento__icontains=q) |
            Q(cultivo__cultivo__icontains=q)
        )

    # Ya no usamos paginación
    return render(request, 'catalogo/enfermedad_list.html', {
        'enfermedades': enfermedades,
        'q': q
    })

def detalle_enfermedad(request, pk):
    enfermedad = get_object_or_404(Enfermedad, pk=pk)
    return render(request, 'catalogo/enfermedad_detail.html', {'enfermedad': enfermedad})


def crear_enfermedad(request):
    if request.method == 'POST':
        form = EnfermedadForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Enfermedad creada correctamente.")
            return redirect('catalogo:enfermedad_list')
    else:
        form = EnfermedadForm()
    return render(request, 'catalogo/enfermedad_form.html', {'form': form, 'modo': 'crear'})


def editar_enfermedad(request, pk):
    enfermedad = get_object_or_404(Enfermedad, pk=pk)
    if request.method == 'POST':
        form = EnfermedadForm(request.POST, instance=enfermedad)
        if form.is_valid():
            form.save()
            messages.success(request, "Enfermedad actualizada correctamente.")
            return redirect('catalogo:enfermedad_detail', pk=enfermedad.pk)
    else:
        form = EnfermedadForm(instance=enfermedad)
    return render(request, 'catalogo/enfermedad_form.html', {'form': form, 'modo': 'editar'})

def eliminar_enfermedad(request, pk):
    """
    Elimina una enfermedad vía POST sin página de confirmación.
    Entradas: pk (int)
    Salidas: redirección a lista con mensaje.
    """
    obj = get_object_or_404(Enfermedad, pk=pk)
    nombre = obj.enfermedad
    obj.delete()
    messages.success(request, f"Enfermedad «{nombre}» eliminada correctamente.")
    return redirect('catalogo:enfermedad_list')
