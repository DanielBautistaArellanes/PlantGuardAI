import os
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

from entrenamiento.forms import FormularioHiperparametros
from entrenamiento.models import Modelo
from entrenamiento.ultralitics import ejecutar_entrenamiento_clasificacion
from cuentas.models import Usuario


from django.shortcuts import render, redirect
from django.contrib import messages

from entrenamiento.forms import FormularioHiperparametros
from entrenamiento.ultralitics import ejecutar_entrenamiento_clasificacion
from cuentas.models import Usuario


def nuevo_entrenamiento(request):

    usuario = Usuario.objects.first()

    if not usuario:
        messages.error(request, "No existen usuarios en el sistema.")
        return redirect("conjunto_datos:dataset_list")

    if request.method == "POST":
        form = FormularioHiperparametros(request.POST)

        if form.is_valid():

            nombre_modelo_usuario = form.cleaned_data["nombre_modelo"]
            arquitectura = form.cleaned_data["arquitectura"]
            dataset_obj = form.cleaned_data["dataset"]

            ruta_zip = dataset_obj.ruta.path
            dataset_path = ruta_zip.replace(".zip", "")

            epocas = form.cleaned_data["epocas"]
            batch = form.cleaned_data["batch_size"]
            lr = form.cleaned_data["lr"]
            optim = form.cleaned_data["optimizador"]

            resultado = ejecutar_entrenamiento_clasificacion(
                arquitectura=arquitectura,
                dataset_obj=dataset_obj,
                dataset_path=dataset_path,
                epocas=epocas,
                batch=batch,
                lr=lr,
                optimizador=optim,
                usuario=usuario,
                nombre_modelo_usuario=nombre_modelo_usuario
            )

            messages.success(request, "Entrenamiento finalizado correctamente.")
            return redirect("entrenamiento:resultados_entrenamiento", pk=resultado["id_modelo"])

        print("ERRORES DEL FORM:", form.errors)
        messages.error(request, "Revisa los parámetros del entrenamiento.")

    else:
        form = FormularioHiperparametros()

    return render(request, "training/nuevo.html", {"form": form})



def resultados_entrenamiento(request, pk):
    modelo = get_object_or_404(Modelo, id_Modelo=pk)
    return render(request, "training/resultados.html", {"modelo": modelo})


def lista_entrenamiento(request):
    entrenamientos = Modelo.objects.values(
        "id_Modelo",
        "fk_id_Dataset",
        "fk_id_Usuario",
        "arquitectura",   
        "accuracy",
    )
    return render(request, "training/list.html", {"entrenamientos": entrenamientos})
