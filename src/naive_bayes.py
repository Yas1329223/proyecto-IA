import math
import pickle
from collections import defaultdict


class NaiveBayesClassifier:
    def __init__(self):
        self.vocabulary = set()
        self.class_priors = {}       # log P(c)
        self.word_log_probs = {}     # log P(palabra|clase)
        self.classes = []
        self._word_counts = {}
        self._class_word_totals = {}

    # entrena el modelo con los documentos y sus etiquetas
    def fit(self, X, y):
        self.classes = list(set(y))
        n_docs = len(y)

        # contar documentos por clase
        class_doc_counts = defaultdict(int)
        for label in y:
            class_doc_counts[label] += 1

        # contar palabras por clase y construir vocabulario
        word_counts = {c: defaultdict(int) for c in self.classes}
        for tokens, label in zip(X, y):
            for token in tokens:
                word_counts[label][token] += 1
                self.vocabulary.add(token)

        V = len(self.vocabulary)

        # probabilidad a priori: log P(c)
        self.class_priors = {
            c: math.log(class_doc_counts[c] / n_docs)
            for c in self.classes
        }

        # verosimilitud con Laplace Smoothing: log P(palabra|clase)
        self.word_log_probs = {}
        self._class_word_totals = {}

        for c in self.classes:
            total = sum(word_counts[c].values())
            self._class_word_totals[c] = total
            denominador = total + V

            self.word_log_probs[c] = {}
            for word in self.vocabulary:
                count = word_counts[c].get(word, 0)
                self.word_log_probs[c][word] = math.log((count + 1) / denominador)

            # probabilidad para palabras no vistas
            self.word_log_probs[c]["__UNK__"] = math.log(1 / denominador)

        self._word_counts = word_counts

    # clasifica un solo documento y devuelve la clase predicha
    def predict_one(self, tokens):
        scores = {}
        for c in self.classes:
            score = self.class_priors[c]
            for token in tokens:
                if token in self.word_log_probs[c]:
                    score += self.word_log_probs[c][token]
                else:
                    score += self.word_log_probs[c]["__UNK__"]
            scores[c] = score
        return max(scores, key=scores.get)

    # clasifica una lista de documentos
    def predict(self, X):
        return [self.predict_one(tokens) for tokens in X]

    # devuelve probabilidades normalizadas por clase (para las barras de confianza)
    def predict_proba(self, tokens):
        raw_scores = {}
        for c in self.classes:
            score = self.class_priors[c]
            for token in tokens:
                if token in self.word_log_probs[c]:
                    score += self.word_log_probs[c][token]
                else:
                    score += self.word_log_probs[c]["__UNK__"]
            raw_scores[c] = score

        # softmax para convertir log-scores en probabilidades
        max_score = max(raw_scores.values())
        exp_scores = {c: math.exp(s - max_score) for c, s in raw_scores.items()}
        total = sum(exp_scores.values())
        return {c: round(v / total, 4) for c, v in exp_scores.items()}

    # guarda el modelo en un archivo
    def save(self, filepath):
        data = {
            "vocabulary":     self.vocabulary,
            "class_priors":   self.class_priors,
            "word_log_probs": self.word_log_probs,
            "classes":        self.classes,
        }
        with open(filepath, "wb") as f:
            pickle.dump(data, f)
        print(f"Modelo guardado en: {filepath}")

    # carga el modelo desde un archivo
    def load(self, filepath):
        with open(filepath, "rb") as f:
            data = pickle.load(f)
        self.vocabulary     = data["vocabulary"]
        self.class_priors   = data["class_priors"]
        self.word_log_probs = data["word_log_probs"]
        self.classes        = data["classes"]
        print(f"Modelo cargado desde: {filepath}")
