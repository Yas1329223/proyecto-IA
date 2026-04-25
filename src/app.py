import os
import sys
import uuid
import pickle
from flask import Flask, request, jsonify, render_template

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from preprocessing import preprocess
from naive_bayes import NaiveBayesClassifier

BASE_DIR     = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH   = os.path.join(BASE_DIR, "model", "naive_bayes_model.pkl")
METRICS_PATH = os.path.join(BASE_DIR, "model", "metrics.pkl")
TEMPLATES    = os.path.join(BASE_DIR, "templates")
STATIC       = os.path.join(BASE_DIR, "static")

# cargar modelo al iniciar
model = NaiveBayesClassifier()
model.load(MODEL_PATH)

metrics_data = {}
if os.path.exists(METRICS_PATH):
    with open(METRICS_PATH, "rb") as f:
        metrics_data = pickle.load(f)

app = Flask(__name__, template_folder=TEMPLATES, static_folder=STATIC)

ticket_counter = 0

CATEGORY_ICONS = {
    "Soporte Tecnico":  "🖥️",
    "Facturacion":      "💳",
    "Consulta General": "ℹ️",
    "Queja":            "⚠️",
    "Cancelacion":      "❌",
}

CATEGORY_COLORS = {
    "Soporte Tecnico":  "#7c6cf0",
    "Facturacion":      "#d63384",
    "Consulta General": "#b048c8",
    "Queja":            "#e07aad",
    "Cancelacion":      "#9b59b6",
}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/stats")
def stats():
    return jsonify({"total": ticket_counter})


@app.route("/classify", methods=["POST"])
def classify():
    global ticket_counter
    data        = request.get_json(force=True)
    subject     = data.get("subject", "").strip()
    description = data.get("description", "").strip()

    if not description and not subject:
        return jsonify({"error": "Ingresa al menos el asunto o la descripción."}), 400

    tokens = preprocess(subject + " " + description)

    if not tokens:
        return jsonify({"error": "El texto no contiene palabras reconocibles."}), 400

    category     = model.predict_one(tokens)
    proba        = model.predict_proba(tokens)
    proba_sorted = dict(sorted(proba.items(), key=lambda x: x[1], reverse=True))

    ticket_counter += 1
    ticket_id = "TKT-" + str(uuid.uuid4())[:8].upper()

    return jsonify({
        "ticket_id":     ticket_id,
        "category":      category,
        "icon":          CATEGORY_ICONS.get(category, "📋"),
        "color":         CATEGORY_COLORS.get(category, "#6b7280"),
        "probabilities": proba_sorted,
    })


@app.route("/metrics")
def metrics():
    if not metrics_data:
        return jsonify({"error": "Métricas no disponibles. Ejecuta train.py primero."}), 404
    return jsonify(metrics_data)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
