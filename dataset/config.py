"""All the dataset settings in one place."""

from pathlib import Path

FOLDER = Path(__file__).resolve().parent
SOURCES = FOLDER / "sources"
OUTPUT = FOLDER / "output"

SENTENCE_COUNT = 50_000
VALID_SHARE = 0.65
NOISY_SHARE = 0.45

TRAIN_SHARE = 0.80
VALIDATION_SHARE = 0.10   # the last 10% is the test set

SEED = 42
