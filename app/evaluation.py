"""Retrieval, classification, and latency evaluation metrics."""

import math


def recall_at_k(expected: list[str], results: list[list[str]], k: int) -> float:
    """Fraction of queries whose expected doc_id appears in the top k results."""
    if not expected or k <= 0:
        return 0.0
    hits = sum(exp in res[:k] for exp, res in zip(expected, results, strict=True))
    return hits / len(expected)


def mean_reciprocal_rank(expected: list[str], results: list[list[str]]) -> float:
    """Average 1 / rank of the first matching doc_id across queries."""
    if not expected:
        return 0.0
    total = 0.0
    for exp, res in zip(expected, results, strict=True):
        if exp in res:
            total += 1.0 / (res.index(exp) + 1)
    return total / len(expected)


def precision_recall_f1(
    truth: list[str], guess: list[str], label: str
) -> tuple[float, float, float]:
    """Compute per-class precision, recall, and F1 score."""
    pairs = list(zip(truth, guess, strict=True))
    tp = sum(t == label and g == label for t, g in pairs)
    fp = sum(t != label and g == label for t, g in pairs)
    fn = sum(t == label and g != label for t, g in pairs)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return precision, recall, f1


def percentile(values: list[float], percent: float) -> float:
    """Nearest-rank percentile for non-empty sequences (0.0 when empty)."""
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, math.ceil(percent / 100 * len(ordered)) - 1))
    return ordered[index]
