import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import PorterStemmer

# descargar recursos de NLTK si no están disponibles
def descargar_nltk():
    for recurso in ["punkt", "stopwords", "punkt_tab"]:
        try:
            nltk.data.find(f"tokenizers/{recurso}")
        except LookupError:
            nltk.download(recurso, quiet=True)
    try:
        nltk.data.find("corpora/stopwords")
    except LookupError:
        nltk.download("stopwords", quiet=True)

descargar_nltk()

STOP_WORDS = set(stopwords.words("english"))
STEMMER    = PorterStemmer()


def clean_text(text):
    # minúsculas y eliminar caracteres que no sean letras
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r"[^a-z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def tokenize(text):
    return word_tokenize(text)


def remove_stopwords(tokens):
    # quitar palabras vacías y tokens de un solo carácter
    return [t for t in tokens if t not in STOP_WORDS and len(t) > 1]


def stem(tokens):
    # reducir cada palabra a su raíz
    return [STEMMER.stem(t) for t in tokens]


def preprocess(text):
    # pipeline completo: limpieza → tokenización → stopwords → stemming
    text   = clean_text(text)
    tokens = tokenize(text)
    tokens = remove_stopwords(tokens)
    tokens = stem(tokens)
    return tokens
