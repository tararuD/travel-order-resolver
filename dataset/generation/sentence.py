from dataclasses import dataclass

VALID = "VALID"
INVALID = "INVALID"

CSV_COLUMNS = ["id", "text", "departure", "arrival", "label", "noisy"]


@dataclass(frozen=True)
class Sentence:
    """One row of the dataset. Invalid sentences have no departure or arrival."""

    text: str
    departure: str
    arrival: str
    label: str
    noisy: bool

    def as_csv_row(self, row_id: int) -> list[str | int]:
        return [row_id, self.text, self.departure, self.arrival,
                self.label, int(self.noisy)]
