"""Build the whole dataset: 80% train, 10% validation, 10% test.

    python -m dataset.generate
"""

import csv
import random
from collections import Counter
from pathlib import Path

from dataset import config
from dataset.generation.invalid_sentence import make_invalid_sentence
from dataset.generation.sentence import CSV_COLUMNS, VALID, Sentence
from dataset.generation.valid_sentence import make_valid_sentence
from dataset.loading.places import all_places
from dataset.loading.templates import count_per_file, load_templates


def generate_sentences() -> list[Sentence]:
    """Make the valid sentences, then the invalid ones, and shuffle them."""
    rng = random.Random(config.SEED)

    places = all_places()
    templates = load_templates()
    if not places or not templates:
        raise SystemExit("Missing files in dataset/sources.")

    valid_count = int(config.SENTENCE_COUNT * config.VALID_SHARE)
    invalid_count = config.SENTENCE_COUNT - valid_count

    sentences: list[Sentence] = []
    for _ in range(valid_count):
        noisy = rng.random() < config.NOISY_SHARE
        sentences.append(make_valid_sentence(places, templates, noisy, rng))
    for _ in range(invalid_count):
        noisy = rng.random() < config.NOISY_SHARE
        sentences.append(make_invalid_sentence(places, noisy, rng))

    # Without this, the test set would only contain invalid sentences.
    rng.shuffle(sentences)
    return sentences


def split(sentences: list[Sentence]) -> dict[str, list[Sentence]]:
    train_end = int(len(sentences) * config.TRAIN_SHARE)
    validation_end = train_end + int(len(sentences) * config.VALIDATION_SHARE)
    return {
        "train": sentences[:train_end],
        "validation": sentences[train_end:validation_end],
        "test": sentences[validation_end:],
    }


def write_csv(path: Path, sentences: list[Sentence], first_id: int = 1) -> None:
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(CSV_COLUMNS)
        writer.writerows(
            sentence.as_csv_row(first_id + rank)
            for rank, sentence in enumerate(sentences)
        )


def show_summary(sentences: list[Sentence]) -> None:
    """Print the mix, and check every station can be found in its sentence."""
    labels = Counter(sentence.label for sentence in sentences)
    noisy = sum(sentence.noisy for sentence in sentences)
    broken = sum(
        1 for sentence in sentences
        if sentence.label == VALID
        and (sentence.departure not in sentence.text
             or sentence.arrival not in sentence.text)
    )

    print(f"\n  total:    {len(sentences)}")
    print(f"  valid:    {labels[VALID]}")
    print(f"  invalid:  {len(sentences) - labels[VALID]}")
    print(f"  noisy:    {noisy} ({100 * noisy / len(sentences):.0f}%)")
    print(f"  stations missing from their sentence: {broken}")


def main() -> None:
    print(f"  {len(all_places())} places")
    for file_name, count in count_per_file().items():
        print(f"  {count} templates from {file_name}")

    sentences = generate_sentences()

    config.OUTPUT.mkdir(parents=True, exist_ok=True)
    write_csv(config.OUTPUT / "full.csv", sentences)
    first_id = 1
    for name, part in split(sentences).items():
        write_csv(config.OUTPUT / f"{name}.csv", part, first_id)
        first_id += len(part)
        print(f"  {name}: {len(part)} sentences")

    show_summary(sentences)


if __name__ == "__main__":
    main()
