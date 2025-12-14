import io
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from datetime import datetime, time

from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.contrib import messages
from django.db.models import Q

from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
)
    
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.lib import colors

from .forms import FiltroReportesForm
from entrenamiento.models import Modelo
from evaluacion.models import EvaluacionModelo


# ==========================================================
# Helpers
# ==========================================================

def obtener_ultima_eval(modelo):
    return (
        EvaluacionModelo.objects
        .filter(fk_id_modelo=modelo.id_Modelo)
        .order_by("-id_evaluacion")
        .first()
    )


def obtener_f1_de_modelo(modelo):
    eval_obj = obtener_ultima_eval(modelo)
    return eval_obj.f1_score if eval_obj and eval_obj.f1_score is not None else None


# ==========================================================
# ESTILO PDF
# ==========================================================

def estilo_pdf(story, subtitulo):
    styles = getSampleStyleSheet()
    story.append(Paragraph(
        "<b><font size=22 color='#1F8F55'>PlantGuard AI</font></b>",
        styles["Title"]
    ))
    story.append(Spacer(1, 0.15 * cm))
    story.append(Paragraph(
        f"<font size=12 color='grey'>{subtitulo}</font>",
        styles["Heading2"]
    ))
    story.append(Spacer(1, 0.3 * cm))
    linea = Table([[""]], colWidths=[450])
    linea.setStyle([
        ("LINEBELOW", (0,0), (-1,-1), 2, colors.HexColor("#63E6BE")),
    ])
    story.append(linea)
    story.append(Spacer(1, 0.4 * cm))


# ==========================================================
# VISTA PRINCIPAL (FILTROS)
# ==========================================================

def filtros_reportes(request):
    form = FiltroReportesForm(request.GET or None)

    qs = Modelo.objects.all().select_related("fk_id_Dataset")

    if form.is_valid():
        arquitectura = form.cleaned_data.get("arquitectura")
        dataset = form.cleaned_data.get("dataset")
        acc_min = form.cleaned_data.get("accuracy_min")
        acc_max = form.cleaned_data.get("accuracy_max")
        fecha_desde = form.cleaned_data.get("fecha_desde")
        fecha_hasta = form.cleaned_data.get("fecha_hasta")

        if arquitectura:
            qs = qs.filter(arquitectura__icontains=arquitectura.strip())

        if dataset:
            qs = qs.filter(fk_id_Dataset=dataset)

        if acc_min not in ("", None):
            qs = qs.filter(accuracy__gte=acc_min)

        if acc_max not in ("", None):
            qs = qs.filter(accuracy__lte=acc_max)

        if fecha_desde:
            fecha_desde = datetime.combine(fecha_desde, time(0, 0, 0))
            qs = qs.filter(fecha_creacion__gte=fecha_desde)

        if fecha_hasta:
            fecha_hasta = datetime.combine(fecha_hasta, time(23, 59, 59))
            qs = qs.filter(fecha_creacion__lte=fecha_hasta)

    modelos = list(qs.order_by("-id_Modelo"))

    for m in modelos:
        m.f1_eval = obtener_f1_de_modelo(m)

    return render(request, "reportes/filtros.html", {
        "form": form,
        "modelos": modelos,
    })


# ==========================================================
# RESULTADOS (con filtros)
# ==========================================================

def resultados_reportes(request):
    form = FiltroReportesForm(request.GET or None)

    qs = Modelo.objects.all().select_related("fk_id_Dataset")

    if form.is_valid():
        arquitectura = form.cleaned_data.get("arquitectura")
        dataset = form.cleaned_data.get("dataset")
        acc_min = form.cleaned_data.get("accuracy_min")
        acc_max = form.cleaned_data.get("accuracy_max")
        fecha_desde = form.cleaned_data.get("fecha_desde")
        fecha_hasta = form.cleaned_data.get("fecha_hasta")

        if arquitectura:
            qs = qs.filter(
                Q(arquitectura__icontains=arquitectura.strip()) |
                Q(arquitectura__icontains=arquitectura.replace("YOLOv", "YOLO"))
            )

        if dataset:
            qs = qs.filter(fk_id_Dataset=dataset)

        if acc_min not in ("", None):
            qs = qs.filter(accuracy__gte=acc_min)

        if acc_max not in ("", None):
            qs = qs.filter(accuracy__lte=acc_max)

        if fecha_desde:
            fecha_desde = datetime.combine(fecha_desde, time(0, 0, 0))
            qs = qs.filter(fecha_creacion__gte=fecha_desde)

        if fecha_hasta:
            fecha_hasta = datetime.combine(fecha_hasta, time(23, 59, 59))
            qs = qs.filter(fecha_creacion__lte=fecha_hasta)

    modelos = list(qs.order_by("-id_Modelo"))

    for m in modelos:
        m.f1_eval = obtener_f1_de_modelo(m)

    return render(request, "reportes/resultados.html", {
        "form": form,
        "modelos": modelos,
        "params": request.GET.urlencode()
    })


# ==========================================================
# RESULTADOS – TODOS
# ==========================================================

def resultados_todos(request):
    modelos = Modelo.objects.all().order_by("-id_Modelo")

    if not modelos:
        messages.info(request, "Aún no hay modelos registrados.")
        return redirect("reportes:filtros_reportes")

    for m in modelos:
        m.f1_eval = obtener_f1_de_modelo(m)

    return render(request, "reportes/resultados.html", {
        "modelos": modelos,
    })


# ==========================================================
# REPORTE 1 — MÉTRICA POR MODELO
# ==========================================================

def reporte_modelos_metrica_pdf(request):
    form = FiltroReportesForm(request.GET or None)
    if not form.is_valid():
        return HttpResponse("Parámetros inválidos", status=400)

    metrica = form.cleaned_data["metrica"]
    arquitectura = form.cleaned_data.get("arquitectura")
    dataset = form.cleaned_data.get("dataset")

    qs = Modelo.objects.all().select_related("fk_id_Dataset")

    if arquitectura:
        qs = qs.filter(
            Q(arquitectura__icontains=arquitectura.strip()) |
            Q(arquitectura__icontains=arquitectura.replace("YOLOv", "YOLO"))
        )

    if dataset:
        qs = qs.filter(fk_id_Dataset=dataset)

    acc_min = form.cleaned_data.get("accuracy_min")
    acc_max = form.cleaned_data.get("accuracy_max")

    if acc_min:
        qs = qs.filter(accuracy__gte=acc_min)

    if acc_max:
        qs = qs.filter(accuracy__lte=acc_max)

    modelos = list(qs.order_by("id_Modelo"))

    if not modelos:
        return HttpResponse("No hay modelos con esos filtros.", status=404)

    nombres = [m.modelo for m in modelos]

    if metrica == "f1_score":
        valores = [obtener_f1_de_modelo(m) or 0.0 for m in modelos]
    else:
        valores = [getattr(m, metrica) for m in modelos]

    valores = np.array(valores, dtype=float)

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(range(len(valores)), valores)
    ax.set_xticks(range(len(valores)))
    ax.set_xticklabels(nombres, rotation=45, ha="right")
    ax.set_ylabel(metrica)
    ax.set_title(f"{metrica} por modelo – Arquitectura {arquitectura or 'todas'}")
    plt.tight_layout()

    graf_buffer = io.BytesIO()
    plt.savefig(graf_buffer, format="png", dpi=150)
    plt.close()
    graf_buffer.seek(0)

    pdf_buffer = io.BytesIO()
    doc = SimpleDocTemplate(pdf_buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    estilo_pdf(story, "Reporte de desempeño de modelos")

    story.append(Paragraph(f"Arquitectura: {arquitectura or 'Todas'}", styles["Normal"]))
    story.append(Paragraph(f"Métrica: {metrica}", styles["Normal"]))
    story.append(Paragraph(f"Modelos incluidos: {len(modelos)}", styles["Normal"]))
    story.append(Paragraph(f"Fecha de generación: {timezone.now().strftime('%d/%m/%Y %H:%M')}", styles["Normal"]))
    story.append(Spacer(1, 0.4 * cm))

    # ------- TABLA ACTUALIZADA -------
    data_tabla = [["Modelo", "Arquitectura", "Dataset", "Accuracy", "Recall", "F1-Score"]]

    for m in modelos:
        f1_val = obtener_f1_de_modelo(m)
        data_tabla.append([
            m.modelo,
            m.arquitectura,
            str(m.fk_id_Dataset),
            f"{m.accuracy:.4f}",
            f"{m.recall:.4f}",
            f"{f1_val:.4f}" if f1_val else "-",
        ])

    tabla = Table(data_tabla, hAlign="LEFT")
    tabla.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ]))

    story.append(tabla)
    story.append(Spacer(1, 0.5 * cm))
    story.append(Image(graf_buffer, width=16 * cm, height=7 * cm))

    doc.build(story)

    pdf_buffer.seek(0)
    return HttpResponse(pdf_buffer, content_type="application/pdf")


# ==========================================================
# REPORTE 2 — COMPARATIVO DE ARQUITECTURAS
# ==========================================================

def reporte_promedio_arquitecturas_pdf(request):
    form = FiltroReportesForm(request.GET or None)
    if not form.is_valid():
        return HttpResponse("Parámetros inválidos", status=400)

    dataset = form.cleaned_data.get("dataset")
    arq1 = form.cleaned_data.get("arquitectura_1")
    arq2 = form.cleaned_data.get("arquitectura_2")

    if not dataset or not arq1 or not arq2 or arq1 == arq2:
        return HttpResponse("Selecciona dataset y dos arquitecturas distintas.", status=400)

    qs = Modelo.objects.filter(
        fk_id_Dataset=dataset
    ).filter(
        Q(arquitectura__icontains=arq1.strip()) |
        Q(arquitectura__icontains=arq1.replace("YOLOv", "YOLO")) |
        Q(arquitectura__icontains=arq2.strip()) |
        Q(arquitectura__icontains=arq2.replace("YOLOv", "YOLO"))
    )

    if not qs.exists():
        return HttpResponse("No hay modelos para esas arquitecturas.", status=404)

    # ------- QUITAMOS PRECISION -------
    metricas = ["recall", "f1_score", "mAP50", "mAP50_95"]

    def promedios(arq):
        modelos = list(qs.filter(
            Q(arquitectura__icontains=arq.strip()) |
            Q(arquitectura__icontains=arq.replace("YOLOv", "YOLO"))
        ))

        ids = [m.id_Modelo for m in modelos]
        evals = EvaluacionModelo.objects.filter(fk_id_modelo__in=ids)

        recall_vals = [m.recall for m in modelos]
        f1_vals = [e.f1_score for e in evals if e.f1_score is not None]
        m50_vals = [m.mAP50 for m in modelos]
        m95_vals = [m.mAP50_95 for m in modelos]

        def avg(v):
            return float(np.mean(v)) if v else 0.0

        return {
            "recall": avg(recall_vals),
            "f1_score": avg(f1_vals),
            "mAP50": avg(m50_vals),
            "mAP50_95": avg(m95_vals),
        }

    prom1 = promedios(arq1)
    prom2 = promedios(arq2)

    x = np.arange(len(metricas))
    width = 0.35

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(x - width/2, [prom1[m] for m in metricas], width, label=arq1)
    ax.bar(x + width/2, [prom2[m] for m in metricas], width, label=arq2)
    ax.set_xticks(x)
    ax.set_xticklabels(metricas)
    ax.legend()
    ax.set_title("Comparación de arquitecturas")
    plt.tight_layout()

    graf_buffer = io.BytesIO()
    plt.savefig(graf_buffer, format="png")
    graf_buffer.seek(0)

    pdf_buffer = io.BytesIO()
    styles = getSampleStyleSheet()
    story = []

    estilo_pdf(story, "Reporte comparativo de arquitecturas")

    data_tabla = [["Métrica", arq1, arq2]]
    for m in metricas:
        data_tabla.append([
            m,
            f"{prom1[m]:.4f}",
            f"{prom2[m]:.4f}",
        ])

    tabla = Table(data_tabla)
    tabla.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.lightgrey),
        ("GRID", (0,0), (-1,-1), 0.5, colors.grey),
        ("ALIGN", (0,0), (-1,-1), "CENTER"),
    ]))

    story.append(tabla)
    story.append(Spacer(1, 0.5 * cm))
    story.append(Image(graf_buffer, width=16 * cm, height=7 * cm))

    doc = SimpleDocTemplate(pdf_buffer, pagesize=letter)
    doc.build(story)

    pdf_buffer.seek(0)
    return HttpResponse(pdf_buffer, content_type="application/pdf")


# ==========================================================
# REPORTE 3 — DETALLE POR MODELO
# ==========================================================

def reporte_detalle_modelo_pdf(request, modelo_id):
    modelo = get_object_or_404(Modelo, pk=modelo_id)
    eval_obj = obtener_ultima_eval(modelo)

    f1_val = eval_obj.f1_score if eval_obj else None
    rec_val = modelo.recall
    acc_val = modelo.accuracy

    pdf_buffer = io.BytesIO()
    story = []
    styles = getSampleStyleSheet()

    estilo_pdf(story, "Reporte de desempeño del modelo")

    desc = f"""
    Nombre del modelo: {modelo.modelo}<br/>
    Arquitectura: {modelo.arquitectura}<br/>
    Dataset: {modelo.fk_id_Dataset}<br/>
    Optimizador: {modelo.optimizador}<br/>
    Épocas: {modelo.epocas}<br/>
    Batch size: {modelo.batch_size}<br/>
    Ruta modelo: {modelo.ruta_modelo}<br/>
    """

    story.append(Paragraph(desc, styles["Normal"]))
    story.append(Spacer(1, 0.4 * cm))

    # ------- GRÁFICA SOLO Accuracy – Recall – F1 -------
    labels = ["Accuracy", "Recall", "F1-Score"]
    vals = [
        acc_val or 0.0,
        rec_val or 0.0,
        f1_val or 0.0,
    ]

    fig, ax = plt.subplots(figsize=(6, 3))
    ax.bar(range(len(vals)), vals)
    ax.set_xticks(range(len(vals)))
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 1)
    ax.set_title("Resumen de métricas")
    plt.tight_layout()

    graf_buffer = io.BytesIO()
    plt.savefig(graf_buffer, format="png")
    plt.close()
    graf_buffer.seek(0)

    story.append(Image(graf_buffer, width=14 * cm, height=6 * cm))
    story.append(Spacer(1, 0.4 * cm))

    # ------- CURVAS -------
    base = modelo.ruta_resultados
    if not os.path.isabs(base):
        base = os.path.join(settings.MEDIA_ROOT, base.lstrip("/ "))

    def agregar_img(nombre_archivo, titulo):
        ruta = os.path.join(base, nombre_archivo)
        if os.path.exists(ruta):
            story.append(Paragraph(titulo, styles["Heading2"]))
            story.append(Image(ruta, width=14 * cm, height=7 * cm))
            story.append(Spacer(1, 0.4 * cm))

    agregar_img("F1_curve.png", "Curva F1-Score")
    agregar_img("R_curve.png", "Curva de Recall")
    agregar_img("confusion_matrix.png", "Matriz de confusión")

    doc = SimpleDocTemplate(pdf_buffer, pagesize=letter)
    doc.build(story)

    pdf_buffer.seek(0)
    return HttpResponse(pdf_buffer, content_type="application/pdf")
