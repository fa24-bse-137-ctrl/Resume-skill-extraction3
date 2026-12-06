"""Runtime helpers used by the Streamlit app."""
import io, json
from pathlib import Path

import joblib
import numpy as np

from config import MODELS_DIR, METRICS_PATH
from extractor import SpacyMatcher, extract_regex, merge, group_skills
from preprocess import clean_text
from skills_db import SKILLS


def read_resume(name: str, data: bytes) -> str:
    ext = Path(name).suffix.lower()
    if ext == ".pdf":
        from pypdf import PdfReader
        return "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(data)).pages)
    if ext == ".docx":
        import docx
        d = docx.Document(io.BytesIO(data))
        parts = [p.text for p in d.paragraphs]
        for t in d.tables:
            for row in t.rows:
                parts += [c.text for c in row.cells]
        return "\n".join(parts)
    return data.decode("utf-8", errors="ignore")


class Analyzer:
    def __init__(self):
        self.metrics = json.loads(METRICS_PATH.read_text())
        self.models = {n: MODELS_DIR / f"category_{n.replace(' ', '_')}.joblib" for n in self.metrics["category_models"]}
        self._loaded = {}
        try:
            self.spacy = SpacyMatcher()
        except ImportError:
            # Keep inference usable in lightweight environments where spaCy is not installed.
            self.spacy = None
        inf = joblib.load(MODELS_DIR / "skill_inference.joblib")
        self.inf_vec, self.inf_model, self.inf_skills = inf["vectorizer"], inf["model"], inf["skills"]
        self.idf = self.metrics["skill_idf"]

    @property
    def best_model(self):
        return self.metrics["best_category_model"]

    def _model(self, name):
        if name not in self._loaded:
            self._loaded[name] = joblib.load(self.models[name])
        return self._loaded[name]

    def predict_category(self, text, model_name=None):
        pipe = self._model(model_name or self.best_model)
        proba = pipe.predict_proba([clean_text(text)])[0]
        order = np.argsort(proba)[::-1][:5]
        return [(pipe.classes_[i], float(proba[i])) for i in order], pipe

    def keywords(self, text, pipe, k=15):
        vec = pipe.named_steps["tfidf"]
        row = vec.transform([clean_text(text)])
        terms = np.array(vec.get_feature_names_out())
        idx = row.toarray()[0].argsort()[::-1][:k]
        return [(terms[i], float(row[0, i])) for i in idx if row[0, i] > 0]

    def extract_skills(self, text, method="Combined"):
        if method == "Dictionary + regex":
            found = extract_regex(text)
        elif method == "spaCy PhraseMatcher":
            found = self.spacy.extract(text) if self.spacy is not None else {}
        else:
            found = merge(extract_regex(text), self.spacy.extract(text)) if self.spacy is not None else extract_regex(text)
        for s, info in found.items():   # TF-IDF style importance: log-scaled TF x corpus IDF
            info["importance"] = float((1 + np.log(info["count"])) * self.idf.get(s, 1.0))
        return found

    def infer_related(self, text, found, threshold=0.6, top=10):
        """ML-inferred skills that are suggested by the resume's context but not mentioned."""
        from extractor import mask_skills
        X = self.inf_vec.transform([clean_text(mask_skills(text))])
        p = self.inf_model.predict_proba(X)[0]
        out = [(s, float(pr)) for s, pr in zip(self.inf_skills, p) if s not in found and pr >= threshold]
        return sorted(out, key=lambda x: -x[1])[:top]

    def analyze(self, text, method="Combined", model_name=None):
        top5, pipe = self.predict_category(text, model_name)
        found = self.extract_skills(text, method)
        return {"category": top5[0][0], "confidence": top5[0][1], "top5": top5, "skills": found,
                "groups": group_skills(found), "keywords": self.keywords(text, pipe),
                "related": self.infer_related(text, found)}

