import os
import zipfile
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.shortcuts import render, redirect, get_object_or_404

from .forms import EvaluacionForm
from .models import DeteccionEnfermedad, EvaluacionModelo
from .services import evaluar_modelo_clasificacion, crear_evaluacion_para_modelo
from catalogo.models import Enfermedad


# =====================================================
# NUEVA EVALUACIÓN
# =====================================================
def nueva_evaluacion(request):

    if request.method == "POST":
        form = EvaluacionForm(request.POST, request.FILES)

        if form.is_valid():

            modelos8 = form.cleaned_data["modelos_yolo8"]
            modelos11 = form.cleaned_data["modelos_yolo11"]
            archivo = form.cleaned_data["archivo"]

            if not modelos8 and not modelos11:
                form.add_error(None, "Debes seleccionar al menos un modelo YOLOv8 o YOLO11.")
                return render(request, "evaluacion/nueva.html", {"form": form})

            imagenes = []
            ext = Path(archivo.name).suffix.lower()
            imagen_exts = {".jpg", ".jpeg", ".png", ".bmp", ".gif"}

            if ext in imagen_exts:  # imagen individual
                ruta_rel = default_storage.save(f"evaluacion/{archivo.name}", archivo)
                ruta_abs = default_storage.path(ruta_rel)
                imagenes.append({"rel": ruta_rel, "abs": ruta_abs})

            elif ext == ".zip":  # ZIP de imágenes
                ruta_zip_rel = default_storage.save(f"evaluacion_zips/{archivo.name}", archivo)
                ruta_zip_abs = default_storage.path(ruta_zip_rel)

                with zipfile.ZipFile(ruta_zip_abs, "r") as z:
                    for info in z.infolist():
                        if info.is_dir():
                            continue
                        inner_ext = Path(info.filename).suffix.lower()
                        if inner_ext not in imagen_exts:
                            continue

                        data = z.read(info.filename)
                        nombre = Path(info.filename).name

                        ruta_rel = default_storage.save(
                            f"evaluacion/{nombre}",
                            ContentFile(data)
                        )
                        ruta_abs = default_storage.path(ruta_rel)
                        imagenes.append({"rel": ruta_rel, "abs": ruta_abs})

            else:
                form.add_error("archivo", "Solo se permiten imágenes o archivos .zip.")
                return render(request, "evaluacion/nueva.html", {"form": form})

            modelo_ref = modelos8[0] if modelos8 else modelos11[0]
            evaluacion_global = crear_evaluacion_para_modelo(
                modelo=modelo_ref,
                usuario_id=request.user.id if request.user.is_authenticated else None,
            )

            resultados = []

            # Procesar imágenes
            for img in imagenes:
                ruta_rel = img["rel"]
                ruta_abs = img["abs"]

                # YOLOv8
                y8_enf = None
                y8_conf = None
                if modelos8:
                    for m in modelos8:
                        out = evaluar_modelo_clasificacion(m, ruta_abs)
                        if y8_conf is None or out["confianza"] > y8_conf:
                            y8_enf = out["enfermedad"]
                            y8_conf = out["confianza"]

                # YOLO11
                y11_enf = None
                y11_conf = None
                if modelos11:
                    for m in modelos11:
                        out = evaluar_modelo_clasificacion(m, ruta_abs)
                        if y11_conf is None or out["confianza"] > y11_conf:
                            y11_enf = out["enfermedad"]
                            y11_conf = out["confianza"]

                deteccion = DeteccionEnfermedad.objects.create(
                    ruta_imagen=ruta_rel,
                    evaluacion=evaluacion_global,
                    fk_id_enfermedad=None,
                    fk_id_cultivoenf=None,
                    severidad=None,
                )

                enfermedad_base = y8_enf or y11_enf

                resultados.append({
                    "det_id": deteccion.id_deteccion,
                    "imagen": deteccion.ruta_imagen,
                    "yolo8_enfermedad": y8_enf,
                    "yolo8_conf": y8_conf,
                    "yolo11_enfermedad": y11_enf,
                    "yolo11_conf": y11_conf,
                    "enfermedad": enfermedad_base,
                })

            request.session["resultados_evaluacion"] = resultados
            request.session["ultima_imagen"] = resultados[0]["imagen"] if resultados else None

            return redirect("evaluacion:resultados")

    else:
        form = EvaluacionForm()

    return render(request, "evaluacion/nueva.html", {"form": form})


# =====================================================
# RESULTADOS + OPINIÓN EXPERTO
# =====================================================
def resultados_evaluacion(request):

    resultados = request.session.get("resultados_evaluacion")
    if not resultados:
        return redirect("evaluacion:nueva")

    # ============================
    # MAPEOS DE NORMALIZACIÓN
    # ============================
    MAPEO_SEVERIDAD = {
        "avanzada": "avanzado",
        "avanzado": "avanzado",
        "alta": "avanzado",
        "severa": "avanzado",
        "grave": "avanzado",

        "intermedia": "intermedio",
        "media": "intermedio",
        "moderada": "intermedio",
        "intermedio": "intermedio",

        "inicial": "inicial",
        "leve": "inicial",
    }

    MAPEO_ENFERMEDAD = {
        "nls": "nls",
        "northern leaf spot": "nls",
        "gls": "gls",
        "gray leaf spot": "gls",
        "nlb": "nlb",
        "northern leaf blight": "nlb",
        "sano": "sano",
    }

    # ============================
    # CÓDIGOS PARA ECM NORMALIZADO
    # ============================
    COD_SEV = {
        "": 0,
        None: 0,
        "sano": 0,
        "inicial": 1,
        "intermedio": 2,
        "avanzado": 3,
    }

    if request.method == "POST":

        metricas_por_eval = {}

        for r in resultados:

            det_id = r["det_id"]
            enf_id = request.POST.get(f"enfermedad_{det_id}")
            sev = request.POST.get(f"severidad_{det_id}")

            deteccion = DeteccionEnfermedad.objects.get(pk=det_id)
            eval_id = deteccion.evaluacion_id

            # ============================
            # EXPERTO
            # ============================
            if enf_id:
                enf_obj = get_object_or_404(Enfermedad, pk=int(enf_id))

                exp_enf_raw = enf_obj.enfermedad.split("-")[0].strip().lower()
                exp_enf_norm = MAPEO_ENFERMEDAD.get(exp_enf_raw, exp_enf_raw)

                exp_sev_raw = sev.lower() if sev else ""
                exp_sev_norm = MAPEO_SEVERIDAD.get(exp_sev_raw, exp_sev_raw)

                deteccion.fk_id_enfermedad = enf_obj.id_Enfermedad
                deteccion.severidad = exp_sev_norm
                deteccion.save()

            else:
                exp_enf_norm = "sano"
                exp_sev_norm = ""

            # ============================
            # PREDICCIÓN YOLO
            # ============================
            etiqueta_yolo = (
                r.get("yolo8_enfermedad")
                or r.get("yolo11_enfermedad")
                or None
            )

            if etiqueta_yolo:
                partes = etiqueta_yolo.split("-")
                yolo_enf_raw = partes[0].strip().lower()
                yolo_sev_raw = partes[1].strip().lower() if len(partes) > 1 else ""

                yolo_enf = MAPEO_ENFERMEDAD.get(yolo_enf_raw, yolo_enf_raw)
                yolo_sev = MAPEO_SEVERIDAD.get(yolo_sev_raw, yolo_sev_raw)

            else:
                yolo_enf = "sano"
                yolo_sev = ""

            # ============================
            # COMPARACIÓN FINAL
            # ============================
            es_tp = (yolo_enf == exp_enf_norm) and (yolo_sev == exp_sev_norm)

            # ============================
            # CREAR ENTRADA MÉTRICAS
            # ============================
            if eval_id not in metricas_por_eval:
                metricas_por_eval[eval_id] = {
                    "TP": 0, "FP": 0, "TOTAL": 0,
                    "MSE_SUM": 0, "MSE_COUNT": 0
                }

            metricas_por_eval[eval_id]["TOTAL"] += 1

            if es_tp:
                metricas_por_eval[eval_id]["TP"] += 1
            else:
                metricas_por_eval[eval_id]["FP"] += 1

            #eror cuadratici
            y_val = COD_SEV.get(yolo_sev, 0)
            e_val = COD_SEV.get(exp_sev_norm, 0)

            mse_raw = (e_val - y_val) ** 2
            metricas_por_eval[eval_id]["MSE_SUM"] += mse_raw
            metricas_por_eval[eval_id]["MSE_COUNT"] += 1
#guardar metricas
        for eval_id, info in metricas_por_eval.items():





        #f1
            TP = info["TP"]  #cargar asiertos y numero de image
            TOTAL = info["TOTAL"]
            incorrectas = TOTAL - TP

            denom = (2 * TP + incorrectas)
            f1 = (2 * TP) / denom if denom > 0 else 0.0











            # eror cudratico
            mse_raw = info["MSE_SUM"] / info["MSE_COUNT"]
            mse_norm = mse_raw / 9  

            ev = EvaluacionModelo.objects.get(pk=eval_id)
            ev.correctas = TP
            ev.incorrectas = incorrectas
            ev.total_predicciones = TOTAL
            ev.f1_score = round(f1, 4)
            ev.error_cuadratico_medio = round(mse_norm, 4)  
            ev.save()

        return redirect("evaluacion:resultados")

    # GET normal
    enfermedades = Enfermedad.objects.all()

    return render(request, "evaluacion/resultados.html", {
        "resultados": resultados,
        "enfermedades": enfermedades
    })



# =====================================================
# LISTA RESUMIDA
# =====================================================
def list(request):

    evaluaciones_qs = (
        EvaluacionModelo.objects
        .select_related("dataset")
        .all()
        .order_by("dataset_id", "fk_id_modelo", "id_evaluacion")
    )

    grupos = {}

    for ev in evaluaciones_qs:
        key = (ev.dataset_id, ev.fk_id_modelo)

        if key not in grupos:
            grupos[key] = {
                "id_evaluacion": ev.id_evaluacion,
                "dataset": ev.dataset,
                "fk_id_modelo": ev.fk_id_modelo,
                "correctas": 0,
                "incorrectas": 0,
                "total_predicciones": 0,
                "f1_score": 0.0,
                "ecm": ev.error_cuadratico_medio or 0.0,
            }

        g = grupos[key]
        g["correctas"] += ev.correctas or 0
        g["incorrectas"] += ev.incorrectas or 0
        g["total_predicciones"] += ev.total_predicciones or 0

    for g in grupos.values():
        TP = g["correctas"]
        FP_FN = g["incorrectas"]
        denom = (2 * TP + FP_FN)
        f1 = (2 * TP) / denom if denom > 0 else 0.0

        g["f1_score"] = round(f1, 4)

    evaluaciones = sorted(grupos.values(), key=lambda x: x["id_evaluacion"], reverse=False)

    return render(request, "evaluacion/list.html", {"evaluaciones": evaluaciones})


# =====================================================
# MÉTRICAS GLOBALES
# =====================================================
def metricas_evaluacion(request):

    resultados = request.session.get("resultados_evaluacion")
    if not resultados:
        return redirect("evaluacion:nueva")

    eval_ids = set()
    for r in resultados:
        det = DeteccionEnfermedad.objects.get(pk=r["det_id"])
        eval_ids.add(det.evaluacion_id)

    evaluaciones = EvaluacionModelo.objects.filter(id_evaluacion__in=eval_ids)

    total_TP = sum(ev.correctas or 0 for ev in evaluaciones)
    total_incorrectas = sum(ev.incorrectas or 0 for ev in evaluaciones)

    total_pred = total_TP + total_incorrectas

    denom = (2 * total_TP + total_incorrectas)
    f1_global = (2 * total_TP) / denom if denom > 0 else 0.0

    resumen = {
        "correctas": total_TP,
        "incorrectas": total_incorrectas,
        "total_pred": total_pred,
        "f1": round(f1_global, 4),
    }

    # Gráfica
    valores = np.array([
        resumen["correctas"],
        resumen["incorrectas"],
        resumen["f1"],
    ])
    etiquetas = ["Correctas", "Incorrectas", "F1-score"]

    fig, ax = plt.subplots(figsize=(6, 4))
    barras = ax.bar(etiquetas, valores, color=["#63E6BE", "#FF6B6B", "#4D96FF"])
    ax.set_title("Métricas Globales de Evaluación")
    ax.set_ylabel("Valor")
    ax.bar_label(barras, fmt="%.2f")
    ax.grid(axis="y", linestyle="--", alpha=0.5)

    metricas_dir = os.path.join(settings.MEDIA_ROOT, "metricas")
    os.makedirs(metricas_dir, exist_ok=True)
    grafica_path = os.path.join(metricas_dir, "grafica_metricas.png")
    plt.tight_layout()
    plt.savefig(grafica_path)
    plt.close(fig)

    grafica_url = os.path.join(settings.MEDIA_URL, "metricas/grafica_metricas.png")

    return render(request, "evaluacion/metrica.html", {
        "resumen": resumen,
        "evaluaciones": evaluaciones,
        "grafica_url": grafica_url,
    })
