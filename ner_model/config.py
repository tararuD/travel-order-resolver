"""Model settings. The main ones can be changed with environment variables."""

import os
from pathlib import Path

FOLDER = Path(__file__).resolve().parent

BASE_MODEL = os.getenv("BASE_MODEL", "distilbert-base-multilingual-cased")
MODEL_DIR = FOLDER / os.getenv("MODEL_DIR", "trained")

EPOCHS = 3
BATCH_SIZE = 16
LEARNING_RATE = 5e-5
MAX_LENGTH = 64   # in subwords, our sentences are short
WEIGHT_DECAY = 0.01

KEEP_LAYERS = int(os.getenv("KEEP_LAYERS", "0"))   # 0 keeps all 6 layers
