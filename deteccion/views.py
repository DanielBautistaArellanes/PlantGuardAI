import os
import zipfile
import tempfile
from django.conf import settings
from django.shortcuts import render
from ultralytics import YOLO

from entrenamiento.models import Modelo
from catalogo.models import Cultivo
from .forms import DeteccionForm


def correr_modelo(modelo_path, imagen):
    """Ejecuta YOLO cls y devuelve clase y confianza."""
    try:
        model = YOLO(modelo_path)
        result = model(imagen)[0]

        clase = result.names[result.probs.top1]     
        confianza = float(result.probs.top1conf)

        return clase, confianza

    except Exception:
        return None, None


def deteccion_view(request):
    form = DeteccionForm(request.POST or None, request.FILES or None)

    if request.method == "POST" and form.is_valid():

        cultivo = form.cleaned_data["cultivo"]
        archivo = request.FILES["archivo"]

        # ================
        # 1) FILTRAR MODELOS POR CULTIVO
        # ================
        modelos = Modelo.objects.filter(
            fk_id_Dataset__cultivo=cultivo
        )

        mejor_yolo11 = modelos.filter(
            arquitectura="YOLO11-cls"
        ).order_by("-accuracy").first()

        mejor_yolov8 = modelos.filter(
            arquitectura="YOLOv8-cls"
        ).order_by("-accuracy").first()

        modelos_top = []
        if mejor_yolo11:
            modelos_top.append(mejor_yolo11)
        if mejor_yolov8:
            modelos_top.append(mejor_yolov8)

        if not modelos_top:
            return render(request, "deteccion/deteccion.html", {
                "form": form,
                "error": "No existen modelos entrenados para este cultivo."
            })

        # ================
        # 2) PROCESAR ARCHIVO / ZIP
        # ================
        temp_dir = tempfile.mkdtemp()
        rutas_imagenes = []

        if archivo.name.lower().endswith(".zip"):
            zip_path = os.path.join(temp_dir, archivo.name)

            with open(zip_path, "wb+") as dest:
                for chunk in archivo.chunks():
                    dest.write(chunk)

            with zipfile.ZipFile(zip_path, "r") as z:
                z.extractall(temp_dir)

            for fname in os.listdir(temp_dir):
                if fname.lower().endswith((".jpg", ".jpeg", ".png")):
                    rutas_imagenes.append(os.path.join(temp_dir, fname))

        else:
            img_path = os.path.join(temp_dir, archivo.name)
            with open(img_path, "wb+") as dest:
                for chunk in archivo.chunks():
                    dest.write(chunk)
            rutas_imagenes.append(img_path)

        # ================
        # 3) COPIAR IMÁGENES A MEDIA PARA MOSTRARLAS
        # ================
        media_results_dir = os.path.join(settings.MEDIA_ROOT, "deteccion_resultados")
        os.makedirs(media_results_dir, exist_ok=True)

        resultados_globales = []

        for modelo in modelos_top:
            resultados = []

            for img in rutas_imagenes:

                clase, conf = correr_modelo(modelo.ruta_modelo, img)

                # Copiar imagen a media
                nombre = os.path.basename(img)
                destino = os.path.join(media_results_dir, nombre)

                with open(img, "rb") as fsrc:
                    with open(destino, "wb") as fdst:
                        fdst.write(fsrc.read())

                ruta_publica = f"deteccion_resultados/{nombre}"

                resultados.append({
                    "imagen": ruta_publica,
                    "clase": clase,
                    "confianza": conf,
                })

            resultados_globales.append({
                "modelo": modelo.modelo,
                "arquitectura": modelo.arquitectura,
                "accuracy": modelo.accuracy,
                "resultados": resultados
            })

        # ================
        # 4) RENDER
        # ================
        return render(request, "deteccion/resultado.html", {
            "resultados": resultados_globales,
            "cultivo": cultivo,
        })

    return render(request, "deteccion/deteccion.html", {"form": form})
