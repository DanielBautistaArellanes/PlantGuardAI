import os
import numpy as np
from ultralytics import YOLO
from sklearn.preprocessing import LabelEncoder, label_binarize
from sklearn.metrics import (
    recall_score, precision_score,
    average_precision_score
)


def evaluar_modelo_metricas_principales(best_model_path, dataset_path):
    """
    Evalúa modelo YOLO sobre dataset_path/val/ y retorna:
    accuracy, recall, mAP50, mAP50_95
    """

    # ====================================
    # FIX: carpeta val real
    # ====================================
    val_path = os.path.join(dataset_path, "val")

    print("VAL PATH:", val_path)

    if not os.path.exists(val_path):
        print("NO EXISTE /val/ en:", val_path)
        return {
            "accuracy": 0,
            "recall": 0,
            "mAP50": 0,
            "mAP50_95": 0
        }

    model = YOLO(best_model_path)

    y_true = []
    y_pred = []
    y_proba = []

    for clase_real in sorted(os.listdir(val_path)):
        clase_path = os.path.join(val_path, clase_real)
        if not os.path.isdir(clase_path):
            continue

        for archivo in os.listdir(clase_path):
            ruta_img = os.path.join(clase_path, archivo)

            y_true.append(clase_real)

            pred = model.predict(ruta_img, verbose=False)[0]
            clase_pred = pred.names[pred.probs.top1]
            y_pred.append(clase_pred)
            y_proba.append(pred.probs.data.cpu().numpy())

    if len(y_true) == 0:
        print("NO SE ENCONTRARON IMÁGENES EN VAL")
        return {
            "accuracy": 0,
            "recall": 0,
            "mAP50": 0,
            "mAP50_95": 0
        }

    encoder = LabelEncoder()
    y_true_n = encoder.fit_transform(y_true)
    y_pred_n = encoder.transform(y_pred)

    accuracy = float(np.mean(y_true_n == y_pred_n))
    recall = float(recall_score(y_true_n, y_pred_n, average="macro"))

    y_true_bin = label_binarize(y_true_n, classes=range(len(encoder.classes_)))
    y_proba = np.array(y_proba)

    mAP50 = float(average_precision_score(y_true_bin, y_proba, average="macro"))
    mAP50_95 = float(precision_score(y_true_n, y_pred_n, average="macro"))

    return {
        "accuracy": accuracy,
        "recall": recall,
        "mAP50": mAP50,
        "mAP50_95": mAP50_95
    }
