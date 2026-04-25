# HelpDesk AI — Clasificador de Tickets con Naïve Bayes

Sistema de clasificación automática de tickets de soporte técnico usando Naïve Bayes Multinomial implementado desde cero.

## Categorías
| Categoría | Descripción |
|---|---|
| Soporte Tecnico | Problemas técnicos con productos/servicios |
| Facturacion | Consultas sobre cobros y pagos |
| Consulta General | Preguntas generales |
| Queja | Reclamos sobre el servicio |
| Cancelacion | Solicitudes de cancelación |

## Instalación

```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Colocar el dataset en data/
#    Nombre esperado: customer_support_tickets.csv
#    Dataset: https://www.kaggle.com/datasets/suraj520/customer-support-ticket-dataset

# 3. Entrenar el modelo (genera model/naive_bayes_model.pkl)
python src/train.py

# 4. Iniciar la aplicación web
python src/app.py
# → Abrir http://localhost:5000
```

## Estructura de archivos

```
Proyecto/
├── data/
│   └── customer_support_tickets.csv   ← dataset
├── model/
│   ├── naive_bayes_model.pkl          ← modelo entrenado
│   └── metrics.pkl                    ← métricas K-Folds
├── src/
│   ├── preprocessing.py  ← limpieza, tokenización, stemming
│   ├── naive_bayes.py    ← algoritmo Naïve Bayes Multinomial
│   ├── train.py          ← entrenamiento + K-Folds + métricas
│   └── app.py            ← servidor Flask
├── templates/
│   └── index.html        ← interfaz web
├── static/
│   ├── style.css
│   └── app.js
└── requirements.txt
```

## Tecnologías

| Capa | Tecnología |
|---|---|
| Backend / Modelo | Python 3.11+ |
| Preprocesamiento | NLTK (tokenización, stopwords, stemming) |
| Persistencia del modelo | pickle |
| Servidor web | Flask |
| Frontend | HTML + CSS + JavaScript |

## Algoritmo

### Naïve Bayes Multinomial (implementación manual)

**Probabilidad a priori:**
```
P(c) = docs_en_clase_c / total_docs
```

**Verosimilitud con Laplace Smoothing:**
```
P(w|c) = (count(w,c) + 1) / (total_palabras_en_c + |V|)
```

**Inferencia con suma de logaritmos:**
```
clase* = argmax_c [ log P(c) + Σ log P(w_i | c) ]
```

### K-Folds Cross Validation (manual, K=5)

El dataset se divide estratificadamente en 5 particiones. Se entrena y evalúa 5 veces, rotando la partición de prueba. Las métricas se promedian entre los folds.
