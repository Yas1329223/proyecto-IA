import os
import math
import random
import pickle
import csv
from collections import defaultdict

from preprocessing import preprocess
from naive_bayes import NaiveBayesClassifier

BASE_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH  = os.path.join(BASE_DIR, "data", "bitext_customer_support.csv")
MODEL_PATH = os.path.join(BASE_DIR, "model", "naive_bayes_model.pkl")

# traducción de intents al español
INTENT_MAP = {
    "cancel_order":             "Cancelar Pedido",
    "change_order":             "Modificar Pedido",
    "change_shipping_address":  "Cambiar Dirección de Envío",
    "check_cancellation_fee":   "Consultar Cargo por Cancelación",
    "check_invoice":            "Consultar Factura",
    "check_payment_methods":    "Consultar Métodos de Pago",
    "check_refund_policy":      "Consultar Política de Reembolso",
    "complaint":                "Queja",
    "contact_customer_service": "Contactar Servicio al Cliente",
    "contact_human_agent":      "Hablar con Agente Humano",
    "create_account":           "Crear Cuenta",
    "delete_account":           "Eliminar Cuenta",
    "delivery_options":         "Opciones de Entrega",
    "delivery_period":          "Plazo de Entrega",
    "edit_account":             "Editar Cuenta",
    "get_invoice":              "Obtener Factura",
    "get_refund":               "Solicitar Reembolso",
    "newsletter_subscription":  "Suscripción a Newsletter",
    "payment_issue":            "Problema de Pago",
    "place_order":              "Realizar Pedido",
    "recover_password":         "Recuperar Contraseña",
    "registration_problems":    "Problemas de Registro",
    "review":                   "Dejar Reseña",
    "set_up_shipping_address":  "Configurar Dirección de Envío",
    "switch_account":           "Cambiar Cuenta",
    "track_order":              "Rastrear Pedido",
    "track_refund":             "Rastrear Reembolso",
}


def load_dataset(path):
    X, y = [], []
    print(f"Cargando dataset: {path}")
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            instruction = row.get("instruction", "") or ""
            intent      = row.get("intent", "") or ""

            label = INTENT_MAP.get(intent.strip())
            if label is None:
                continue

            tokens = preprocess(instruction)
            if tokens:
                X.append(tokens)
                y.append(label)

    print(f"  {len(X)} instancias, {len(set(y))} clases: {sorted(set(y))}")
    return X, y


def k_folds_split(X, y, k=5, seed=42):
    # divide el dataset en k particiones estratificadas
    class_indices = defaultdict(list)
    for i, label in enumerate(y):
        class_indices[label].append(i)

    rng = random.Random(seed)
    for label in class_indices:
        rng.shuffle(class_indices[label])

    # asignar índices a folds de forma round-robin por clase
    folds = [[] for _ in range(k)]
    for label, indices in class_indices.items():
        for i, idx in enumerate(indices):
            folds[i % k].append(idx)

    splits = []
    for fold_idx in range(k):
        test_indices = set(folds[fold_idx])
        train_X, train_y, test_X, test_y = [], [], [], []
        for i in range(len(X)):
            if i in test_indices:
                test_X.append(X[i])
                test_y.append(y[i])
            else:
                train_X.append(X[i])
                train_y.append(y[i])
        splits.append((train_X, train_y, test_X, test_y))

    return splits


def compute_metrics(y_true, y_pred, classes):
    # calcular precisión, recall, F1 y matriz de confusión manualmente
    confusion = {c: defaultdict(int) for c in classes}
    for real, pred in zip(y_true, y_pred):
        confusion[real][pred] += 1

    metrics = {}
    for c in classes:
        tp = confusion[c][c]
        fp = sum(confusion[other][c] for other in classes if other != c)
        fn = sum(confusion[c][other] for other in classes if other != c)

        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall    = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1        = (2 * precision * recall / (precision + recall)
                     if (precision + recall) > 0 else 0.0)

        metrics[c] = {"precision": precision, "recall": recall, "f1": f1,
                      "tp": tp, "fp": fp, "fn": fn}

    accuracy = sum(1 for r, p in zip(y_true, y_pred) if r == p) / len(y_true)
    macro_f1 = sum(metrics[c]["f1"] for c in classes) / len(classes)

    return {
        "per_class":       metrics,
        "accuracy":        accuracy,
        "macro_f1":        macro_f1,
        "confusion_matrix": {c: dict(confusion[c]) for c in classes},
    }


def average_metrics(results, classes):
    # promediar métricas de todos los folds
    avg     = {c: {"precision": 0, "recall": 0, "f1": 0} for c in classes}
    avg_acc = 0
    avg_mf1 = 0

    for r in results:
        avg_acc += r["accuracy"]
        avg_mf1 += r["macro_f1"]
        for c in classes:
            for m in ["precision", "recall", "f1"]:
                avg[c][m] += r["per_class"][c][m]

    k = len(results)
    avg_acc /= k
    avg_mf1 /= k
    for c in classes:
        for m in ["precision", "recall", "f1"]:
            avg[c][m] = round(avg[c][m] / k, 4)

    return {"per_class": avg, "accuracy": round(avg_acc, 4),
            "macro_f1":  round(avg_mf1, 4)}


def print_results(avg, classes):
    print("\n" + "="*60)
    print("RESULTADOS K-FOLDS (promedio)")
    print("="*60)
    print(f"{'Clase':<22} {'Precisión':>10} {'Recall':>10} {'F1':>10}")
    print("-"*60)
    for c in classes:
        m = avg["per_class"][c]
        print(f"{c:<22} {m['precision']:>10.4f} {m['recall']:>10.4f} {m['f1']:>10.4f}")
    print("-"*60)
    print(f"{'Accuracy global':<22} {avg['accuracy']:>10.4f}")
    print(f"{'Macro F1':<22} {avg['macro_f1']:>10.4f}")
    print("="*60)


def print_confusion_matrix(cm, classes):
    print("\nMATRIZ DE CONFUSIÓN (último fold)")
    col_w = 14
    print(" " * 24 + "".join(f"{c[:col_w]:>{col_w}}" for c in classes))
    for real in classes:
        row = f"{real:<24}"
        for pred in classes:
            row += f"{cm.get(real, {}).get(pred, 0):>{col_w}}"
        print(row)


def main():
    X, y = load_dataset(DATA_PATH)
    classes = sorted(set(y))
    K = 5

    print(f"\nEjecutando {K}-Folds cross validation...")
    splits = k_folds_split(X, y, k=K)

    fold_results = []
    for i, (train_X, train_y, test_X, test_y) in enumerate(splits):
        modelo = NaiveBayesClassifier()
        modelo.fit(train_X, train_y)
        preds  = modelo.predict(test_X)
        result = compute_metrics(test_y, preds, classes)
        fold_results.append(result)
        print(f"  Fold {i+1}/{K} — Accuracy: {result['accuracy']:.4f}  Macro F1: {result['macro_f1']:.4f}")

    avg = average_metrics(fold_results, classes)
    print_results(avg, classes)
    print_confusion_matrix(fold_results[-1]["confusion_matrix"], classes)

    # entrenar modelo final con todo el dataset
    print("\nEntrenando modelo final con todos los datos...")
    final_model = NaiveBayesClassifier()
    final_model.fit(X, y)
    final_model.save(MODEL_PATH)

    # guardar métricas para mostrarlas en la web
    metrics_path = os.path.join(BASE_DIR, "model", "metrics.pkl")
    with open(metrics_path, "wb") as f:
        pickle.dump({"avg": avg, "classes": classes,
                     "confusion": fold_results[-1]["confusion_matrix"]}, f)
    print(f"Métricas guardadas en: {metrics_path}")


if __name__ == "__main__":
    main()
