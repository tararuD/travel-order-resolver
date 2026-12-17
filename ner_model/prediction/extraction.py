"""Second method: find the trip with the trained model."""

from pathlib import Path

from dataset.labelling.schema import ARRIVAL, DEPARTURE
from ner_model.config import MODEL_DIR


class ModelExtractor:
    """Load the model once, then answer sentence by sentence."""

    def __init__(self, folder: Path | str | None = None) -> None:
        from transformers import pipeline
        from transformers.utils import logging

        self.folder = Path(folder or MODEL_DIR)
        if not self.folder.exists():
            raise SystemExit(
                f"No trained model in {self.folder}.\n"
                "Train it with: python -m ner_model.training.train\n"
                "or use the dictionary method, which needs no model."
            )

        logging.disable_progress_bar()
        self.model = pipeline(
            "token-classification",
            model=str(self.folder),
            tokenizer=str(self.folder),
            # Only the first piece of each word was trained, so trust that one.
            aggregation_strategy="first",
        )

    def __call__(self, text: str) -> tuple[str | None, str | None]:
        """Return (departure, arrival), None for what was not found."""
        stations = self.model(text)
        return best(stations, DEPARTURE), best(stations, ARRIVAL)


def best(stations: list[dict], role: str) -> str | None:
    """Keep the highest score: a first name like Florence can look like a city."""
    candidates = [s for s in stations if s["entity_group"] == role]
    if not candidates:
        return None
    winner = max(candidates, key=lambda s: s["score"])
    return winner["word"].strip(" ,.;:!?-") or None
