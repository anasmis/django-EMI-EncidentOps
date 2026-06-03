"""Training routines for the AI engine.

``train_all()`` (re)builds every model:

* **Text models** (category, priority) — TF-IDF + Logistic Regression trained on
  the French seed corpus plus any real, categorised tickets in the database.
* **Dataset models** (department, resolution time) — trained on
  ``it_incident_dataset.csv`` using one-hot encoded structured features.

Each model is persisted with :mod:`joblib` and a ``metadata.json`` summary is
written alongside for display in the AI dashboard.
"""

from __future__ import annotations

import json
import logging
from datetime import datetime

from django.conf import settings

from . import engine
from .constants import DATASET_PRIORITY_MAP
from .seed_corpus import SEED_EXAMPLES

logger = logging.getLogger(__name__)

FRENCH_STOPWORDS = [
    "le", "la", "les", "un", "une", "des", "de", "du", "et", "ou", "à", "au",
    "aux", "ce", "cet", "cette", "ces", "je", "tu", "il", "elle", "on", "nous",
    "vous", "ils", "elles", "mon", "ma", "mes", "ne", "pas", "plus", "dans",
    "sur", "pour", "par", "avec", "est", "sont", "a", "ai", "qui", "que",
    "quoi", "dont", "où", "se", "sa", "son", "ses", "en", "y", "d", "l", "n",
    "j", "c", "s", "me", "te", "the",
]


def _build_text_dataset():
    """Combine the seed corpus with categorised tickets from the database."""
    texts, categories, priorities = [], [], []
    for text, cat, prio in SEED_EXAMPLES:
        texts.append(text)
        categories.append(cat)
        priorities.append(prio)

    try:
        from tickets.models import Ticket

        rows = (
            Ticket.objects.exclude(category__isnull=True)
            .select_related("category")
            .values_list("title", "description", "category__name", "priority")
        )
        for title, desc, cat_name, prio in rows:
            texts.append(f"{title} {desc}")
            categories.append(cat_name)
            priorities.append(prio)
    except Exception as exc:  # DB not ready, etc.
        logger.info("No ticket data added to training set: %s", exc)

    return texts, categories, priorities


def _train_text_models(meta: dict):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline

    texts, categories, priorities = _build_text_dataset()
    meta["text_samples"] = len(texts)

    def make_pipeline():
        return Pipeline(
            [
                (
                    "tfidf",
                    TfidfVectorizer(
                        lowercase=True,
                        ngram_range=(1, 2),
                        min_df=1,
                        stop_words=FRENCH_STOPWORDS,
                        strip_accents="unicode",
                    ),
                ),
                (
                    "clf",
                    LogisticRegression(max_iter=1000, C=4.0, class_weight="balanced"),
                ),
            ]
        )

    import joblib

    cat_pipe = make_pipeline()
    cat_pipe.fit(texts, categories)
    joblib.dump(cat_pipe, engine.CATEGORY_MODEL)
    meta["categories"] = sorted(set(categories))
    meta["category_train_accuracy"] = round(
        float(cat_pipe.score(texts, categories)), 3
    )

    prio_pipe = make_pipeline()
    prio_pipe.fit(texts, priorities)
    joblib.dump(prio_pipe, engine.PRIORITY_MODEL)
    meta["priority_train_accuracy"] = round(
        float(prio_pipe.score(texts, priorities)), 3
    )


def _train_dataset_models(meta: dict):
    """Train department-routing and resolution-time models on the CSV."""
    import pandas as pd

    path = settings.AI_DATASET_PATH
    if not path.exists():
        logger.warning("Dataset %s not found — skipping dataset models.", path)
        meta["dataset_available"] = False
        return

    df = pd.read_csv(path)
    meta["dataset_available"] = True
    meta["dataset_rows"] = int(len(df))

    from sklearn.compose import ColumnTransformer
    from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
    from sklearn.metrics import accuracy_score, mean_absolute_error
    from sklearn.model_selection import train_test_split
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import OneHotEncoder
    import joblib

    features = ["Incident_Type", "Priority"]
    encoder = ColumnTransformer(
        [("ohe", OneHotEncoder(handle_unknown="ignore"), features)]
    )

    # --- department recommender (classification) ---
    Xd = df[features]
    yd = df["Assigned_Department"]
    Xtr, Xte, ytr, yte = train_test_split(Xd, yd, test_size=0.2, random_state=42)
    dept = Pipeline(
        [("enc", encoder), ("clf", RandomForestClassifier(
            n_estimators=200, random_state=42))]
    )
    dept.fit(Xtr, ytr)
    meta["department_accuracy"] = round(
        float(accuracy_score(yte, dept.predict(Xte))), 3
    )
    dept.fit(Xd, yd)  # refit on all data for production
    joblib.dump(dept, engine.DEPARTMENT_MODEL)

    # --- resolution-time estimator (regression) ---
    Xr = df[features]
    yr = df["Resolution_Time_Hours"]
    Xtr, Xte, ytr, yte = train_test_split(Xr, yr, test_size=0.2, random_state=42)
    res = Pipeline(
        [("enc", encoder), ("reg", RandomForestRegressor(
            n_estimators=200, random_state=42))]
    )
    res.fit(Xtr, ytr)
    meta["resolution_mae_hours"] = round(
        float(mean_absolute_error(yte, res.predict(Xte))), 2
    )
    res.fit(Xr, yr)
    joblib.dump(res, engine.RESOLUTION_MODEL)


def train_all() -> dict:
    """Train every model and return the metadata summary."""
    settings.AI_MODELS_DIR.mkdir(parents=True, exist_ok=True)
    meta: dict = {"trained_at": datetime.utcnow().isoformat() + "Z"}

    _train_text_models(meta)
    _train_dataset_models(meta)

    engine.METADATA_FILE.write_text(
        json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    # Hot-reload the live classifier so predictions use the fresh models.
    engine.IncidentClassifier.instance().reload()
    return meta
