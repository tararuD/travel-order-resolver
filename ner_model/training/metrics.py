"""Score whole stations, not words: "Saint Germain en Laye" counts as one."""

import numpy as np
from seqeval.metrics import f1_score, precision_score, recall_score

from dataset.labelling.schema import LABEL_BY_ID
from ner_model.tokenization.alignment import IGNORE


def compute_metrics(predictions_and_labels) -> dict[str, float]:
    raw_scores, expected_ids = predictions_and_labels
    predicted_ids = np.argmax(raw_scores, axis=-1)

    expected, predicted = to_labels(predicted_ids, expected_ids)
    return {
        "precision": precision_score(expected, predicted),
        "recall": recall_score(expected, predicted),
        "f1": f1_score(expected, predicted),
    }


def to_labels(predicted_ids, expected_ids) -> tuple[list[list[str]], list[list[str]]]:
    """Turn the numbers back into labels, skipping the ignored pieces."""
    expected, predicted = [], []
    for sentence_predicted, sentence_expected in zip(predicted_ids, expected_ids):
        kept = [(p, e) for p, e in zip(sentence_predicted, sentence_expected) if e != IGNORE]
        predicted.append([LABEL_BY_ID[p] for p, _ in kept])
        expected.append([LABEL_BY_ID[e] for _, e in kept])
    return expected, predicted
