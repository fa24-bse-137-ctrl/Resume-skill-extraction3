"""Resume text cleaning for TF-IDF / classification."""
import re
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

_RESUME_NOISE = {"company", "name", "city", "state", "country", "current", "present", "january", "february",
                 "march", "april", "may", "june", "july", "august", "september", "october", "november",
                 "december", "summary", "experience", "skills", "education", "highlights", "accomplishments",
                 "responsible", "including", "worked", "work", "various"}
STOPWORDS = set(ENGLISH_STOP_WORDS) | _RESUME_NOISE

_URL = re.compile(r"https?://\S+|www\.\S+")
_EMAIL = re.compile(r"\S+@\S+")
_PHONE = re.compile(r"\+?\d[\d\-\s().]{7,}\d")
_HTML = re.compile(r"<[^>]+>")
_SUBS = [(re.compile(r"c\+\+"), " cplusplus "), (re.compile(r"c#"), " csharp "),
         (re.compile(r"\.net\b"), " dotnet "), (re.compile(r"node\.js"), " nodejs ")]
_NONALPHA = re.compile(r"[^a-z]+")


def clean_text(text: str) -> str:
    """lowercase -> strip html/urls/emails/phones -> keep tech tokens -> letters only -> drop stopwords."""
    t = str(text).lower()
    t = _HTML.sub(" ", t)
    t = _URL.sub(" ", t)
    t = _EMAIL.sub(" ", t)
    t = _PHONE.sub(" ", t)
    for rx, rep in _SUBS:
        t = rx.sub(rep, t)
    t = _NONALPHA.sub(" ", t)
    return " ".join(w for w in t.split() if len(w) > 1 and w not in STOPWORDS)
