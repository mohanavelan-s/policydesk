"""Classical ML ticket routing: character TF-IDF + LogisticRegression, gated and hashed."""

import csv
import hashlib
import json
import time
from collections import Counter
from functools import lru_cache
from pathlib import Path

import joblib
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline, make_pipeline

from app.evaluation import precision_recall_f1

MIN_MACRO_F1 = 0.75
REVIEW_BELOW = 0.4


def load_rows(path: Path) -> tuple[list[str], list[str]]:
    """Read (texts, categories) from a CSV file with `text` and `category` columns."""
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    return [r["text"] for r in rows], [r["category"] for r in rows]


def build_pipeline() -> Pipeline:
    """Character n-grams (3-5) handle unseen phrasing better than whole-word tokens."""
    return make_pipeline(
        TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True),
        LogisticRegression(C=5, max_iter=2000),
    )


def _score(truth: list[str], guesses: list[str]) -> dict:
    classes = sorted(set(truth))
    per_class = {}
    for label in classes:
        precision, recall, f1 = precision_recall_f1(truth, guesses, label)
        per_class[label] = {
            "precision": round(precision, 3),
            "recall": round(recall, 3),
            "f1": round(f1, 3),
        }
    pairs = list(zip(truth, guesses, strict=True))
    return {
        "rows": len(truth),
        "accuracy": round(sum(t == g for t, g in pairs) / len(truth), 3),
        "macro_f1": round(sum(c["f1"] for c in per_class.values()) / len(classes), 3),
        "per_class": per_class,
        "classes": classes,
        "confusion": [
            [sum(t == a and g == b for t, g in pairs) for b in classes] for a in classes
        ],
    }


def train(data: Path, holdout: Path, out: Path, seed: int = 42) -> dict:
    """Train on `data`, evaluate on random split and `holdout`, and promote only if gated."""
    texts, labels = load_rows(data)
    hold_texts, hold_labels = load_rows(holdout)

    x_train, x_val, y_train, y_val = train_test_split(
        texts, labels, test_size=0.2, random_state=seed, stratify=labels
    )
    split_model = build_pipeline()
    split_model.fit(x_train, y_train)
    random_split = _score(y_val, list(split_model.predict(x_val)))

    full_model = build_pipeline()
    full_model.fit(texts, labels)
    honest = _score(hold_labels, list(full_model.predict(hold_texts)))

    majority = Counter(labels).most_common(1)[0][0]
    baseline_accuracy = round(
        sum(label == majority for label in hold_labels) / len(hold_labels), 3
    )
    promoted = honest["macro_f1"] >= MIN_MACRO_F1 and honest["accuracy"] > baseline_accuracy
    data_sha256 = hashlib.sha256(data.read_bytes()).hexdigest()

    report = {
        "training_rows": len(texts),
        "random_split": random_split,
        "holdout": honest,
        "baseline_accuracy": baseline_accuracy,
        "promoted": promoted,
        "data_sha256": data_sha256,
        "seed": seed,
    }

    if promoted:
        out.mkdir(parents=True, exist_ok=True)
        model_file = out / "triage.joblib"
        joblib.dump(full_model, model_file)
        model_sha256 = hashlib.sha256(model_file.read_bytes()).hexdigest()
        card = {
            "model_sha256": model_sha256,
            "data_sha256": data_sha256,
            "seed": seed,
            "training_rows": len(texts),
            "baseline_accuracy": baseline_accuracy,
            "holdout": honest,
            "sklearn_version": sklearn.__version__,
            "created_at": time.time(),
        }
        (out / "model_card.json").write_text(json.dumps(card, indent=2), encoding="utf-8")

    return report


class Triage:
    def __init__(self, folder: Path):
        card = json.loads((folder / "model_card.json").read_text(encoding="utf-8"))
        model_file = folder / "triage.joblib"
        # Verify integrity before unpickling joblib artifacts.
        if hashlib.sha256(model_file.read_bytes()).hexdigest() != card["model_sha256"]:
            raise RuntimeError("The model file does not match its model card.")
        self.model = joblib.load(model_file)

    def predict(self, text: str) -> tuple[str, float]:
        scores = self.model.predict_proba([text])[0]
        best = int(scores.argmax())
        confidence = float(scores[best])
        if confidence < REVIEW_BELOW:
            return "needs_review", confidence
        return str(self.model.classes_[best]), confidence


@lru_cache(maxsize=4)
def load_triage(folder: str = "var/model") -> Triage | None:
    """Return cached Triage model if trained, or None so tickets go to human review."""
    path = Path(folder)
    if not (path / "triage.joblib").exists() or not (path / "model_card.json").exists():
        return None
    return Triage(path)
