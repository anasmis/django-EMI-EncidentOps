"""IncidentOps Campus — AI classification engine.

The engine answers a single question: given the *title* and *description* of an
incident, what category / priority / department / resolution-time should we
suggest?

It is built in layers so it is useful at every stage of the project's life:

1. **Keyword baseline** — always available, needs zero training data. Matches the
   category keywords stored on each ``Category`` row.
2. **Text ML models** — TF-IDF + Logistic Regression trained on a curated French
   seed corpus and on real tickets as they accumulate. Predict category &
   priority from free text.
3. **Dataset ML models** — trained on the supplied ``it_incident_dataset.csv``
   (1 200 labelled incidents). Predict the responsible department and estimate
   the resolution time.

If the trained models are missing (fresh checkout, "waiting for the database"),
the engine transparently falls back to the keyword baseline. Call
``train_all()`` (or ``python manage.py train_ai``) once data is available.
"""

from __future__ import annotations

import json
import logging
import threading
from dataclasses import asdict, dataclass, field
from pathlib import Path

from django.conf import settings

logger = logging.getLogger(__name__)

MODELS_DIR: Path = settings.AI_MODELS_DIR
CATEGORY_MODEL = MODELS_DIR / "text_category.joblib"
PRIORITY_MODEL = MODELS_DIR / "text_priority.joblib"
DEPARTMENT_MODEL = MODELS_DIR / "dataset_department.joblib"
RESOLUTION_MODEL = MODELS_DIR / "dataset_resolution.joblib"
METADATA_FILE = MODELS_DIR / "metadata.json"

_CODE_TO_DATASET_PRIORITY = {
    "low": "Low",
    "medium": "Medium",
    "high": "High",
    "critical": "Critical",
}


@dataclass
class Suggestion:
    """Structured result returned to the rest of the application."""

    category: str | None = None
    category_confidence: float = 0.0
    priority: str = "medium"
    priority_confidence: float = 0.0
    department: str | None = None
    estimated_hours: float | None = None
    method: str = "keyword"  # "ml" | "keyword"
    scores: dict = field(default_factory=dict)

    def as_dict(self):
        return asdict(self)


class IncidentClassifier:
    """Lazy-loading, thread-safe singleton wrapper around the trained models."""

    _instance: "IncidentClassifier | None" = None
    _lock = threading.Lock()

    def __init__(self):
        self._loaded = False
        self._cat_model = None
        self._prio_model = None
        self._dept_model = None
        self._res_model = None

    @classmethod
    def instance(cls) -> "IncidentClassifier":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    # -- loading ------------------------------------------------------------
    def _load(self):
        if self._loaded:
            return
        import joblib  # local import keeps Django startup fast

        for attr, path in (
            ("_cat_model", CATEGORY_MODEL),
            ("_prio_model", PRIORITY_MODEL),
            ("_dept_model", DEPARTMENT_MODEL),
            ("_res_model", RESOLUTION_MODEL),
        ):
            if path.exists():
                try:
                    setattr(self, attr, joblib.load(path))
                except Exception as exc:  # corrupt / incompatible artifact
                    logger.warning("Could not load %s: %s", path.name, exc)
        self._loaded = True

    def reload(self):
        """Force re-reading the artifacts after a retrain."""
        self._loaded = False
        self._cat_model = self._prio_model = None
        self._dept_model = self._res_model = None
        self._load()

    @property
    def is_trained(self) -> bool:
        self._load()
        return self._cat_model is not None

    def metadata(self) -> dict:
        if METADATA_FILE.exists():
            try:
                return json.loads(METADATA_FILE.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                return {}
        return {}

    # -- prediction ---------------------------------------------------------
    def classify(self, title: str, description: str = "") -> Suggestion:
        self._load()
        text = f"{title} {description}".strip()
        if not text:
            return Suggestion()

        if self._cat_model is not None:
            return self._classify_ml(text)
        return self._classify_keyword(text)

    # -- ML path ------------------------------------------------------------
    def _classify_ml(self, text: str) -> Suggestion:
        from .constants import CATEGORY_TO_INCIDENT_TYPE

        result = Suggestion(method="ml")

        # Category
        proba = self._cat_model.predict_proba([text])[0]
        classes = self._cat_model.classes_
        ranked = sorted(zip(classes, proba), key=lambda x: x[1], reverse=True)
        result.category = ranked[0][0]
        result.category_confidence = round(float(ranked[0][1]), 3)
        result.scores = {c: round(float(p), 3) for c, p in ranked[:5]}

        # Priority (text model if present, else keyword urgency)
        if self._prio_model is not None:
            pproba = self._prio_model.predict_proba([text])[0]
            pclasses = self._prio_model.classes_
            pidx = pproba.argmax()
            result.priority = pclasses[pidx]
            result.priority_confidence = round(float(pproba[pidx]), 3)
        else:
            result.priority = self._keyword_priority(text)

        # Department routing uses the category's configured service (reliable),
        # while the resolution-time estimate comes from the dataset regressor.
        result.department = self._category_department(result.category)
        incident_type = CATEGORY_TO_INCIDENT_TYPE.get(result.category)
        if incident_type:
            result.estimated_hours = self._predict_resolution(
                incident_type, result.priority
            )
        return result

    @staticmethod
    def _category_department(category_name):
        if not category_name:
            return None
        from categories.models import Category

        cat = Category.objects.filter(name=category_name).first()
        return cat.default_department if cat and cat.default_department else None

    def _predict_resolution(self, incident_type: str, priority: str):
        if self._res_model is None:
            return None
        try:
            import pandas as pd

            dataset_priority = _CODE_TO_DATASET_PRIORITY.get(priority, "Medium")
            row = pd.DataFrame(
                [{"Incident_Type": incident_type, "Priority": dataset_priority}]
            )
            return round(float(self._res_model.predict(row)[0]), 1)
        except Exception as exc:
            logger.warning("Resolution prediction failed: %s", exc)
            return None

    # -- keyword baseline ---------------------------------------------------
    def _classify_keyword(self, text: str) -> Suggestion:
        from categories.models import Category

        lowered = text.lower()
        scores = {}
        for cat in Category.objects.filter(is_active=True):
            hits = sum(1 for kw in cat.keyword_list if kw and kw in lowered)
            if hits:
                scores[cat.name] = hits

        result = Suggestion(method="keyword")
        if scores:
            total = sum(scores.values())
            ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
            result.category = ranked[0][0]
            result.category_confidence = round(ranked[0][1] / total, 3)
            result.scores = {k: round(v / total, 3) for k, v in ranked[:5]}
            result.department = self._category_department(result.category)
        result.priority = self._keyword_priority(lowered)
        return result

    @staticmethod
    def _keyword_priority(text: str) -> str:
        text = text.lower()
        critical = ["critique", "tous les", "production", "rançongiciel",
                    "ransomware", "piraté", "fuite", "urgent", "plus personne",
                    "inaccessible pour tous", "perte de données"]
        high = ["panne", "ne fonctionne plus", "inaccessible", "bloqué",
                "erreur", "ne s'allume", "ne répond plus", "attaque", "virus",
                "phishing", "intrusion"]
        if any(k in text for k in critical):
            return "critical"
        if any(k in text for k in high):
            return "high"
        return "medium"


def classify(title: str, description: str = "") -> Suggestion:
    """Module-level convenience wrapper used by views."""
    return IncidentClassifier.instance().classify(title, description)
