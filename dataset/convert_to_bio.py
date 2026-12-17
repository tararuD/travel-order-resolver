"""Turn the CSV files into labelled sentences for the model.

    python -m dataset.convert_to_bio
"""

import csv
import json
import sys
from collections import Counter

from dataset.config import OUTPUT
from dataset.generation.sentence import VALID
from dataset.labelling.labeller import label_sentence
from dataset.labelling.schema import (
    ARRIVAL_START, DEPARTURE_START, ID_BY_LABEL, LABELS,
)

BIO_FOLDER = OUTPUT / "bio"
PARTS = ("train", "validation", "test")


def convert_part(name: str) -> tuple[int, Counter, int]:
    """Label one CSV. Return the sentence count, label counts and anomalies.

    An anomaly is a valid sentence where a station was not found. It should stay at 0.
    """
    with open(OUTPUT / f"{name}.csv", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    BIO_FOLDER.mkdir(parents=True, exist_ok=True)
    counts: Counter = Counter()
    anomalies = 0

    with open(BIO_FOLDER / f"{name}.jsonl", "w", encoding="utf-8") as output:
        for row in rows:
            words, labels = label_sentence(row["text"], row["departure"], row["arrival"])
            counts.update(labels)

            if row["label"] == VALID and not has_both_stations(labels):
                anomalies += 1

            output.write(json.dumps({
                "tokens": words,
                "ner_tags": [ID_BY_LABEL[label] for label in labels],
            }, ensure_ascii=False) + "\n")

    return len(rows), counts, anomalies


def has_both_stations(labels: list[str]) -> bool:
    return DEPARTURE_START in labels and ARRIVAL_START in labels


def show_example(name: str) -> None:
    """Print one sentence with a label next to each word."""
    with open(BIO_FOLDER / f"{name}.jsonl", encoding="utf-8") as file:
        for line in file:
            example = json.loads(line)
            labels = [LABELS[tag] for tag in example["ner_tags"]]
            if DEPARTURE_START in labels:
                print("\nExample:")
                for word, label in zip(example["tokens"], labels):
                    print(f"  {word:20} {label}")
                return


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    for name in PARTS:
        count, label_counts, anomalies = convert_part(name)
        print(f"{name}: {count} sentences, {anomalies} anomalies")
        print(f"  {dict(label_counts)}")
    show_example("train")


if __name__ == "__main__":
    main()
