"""Score an extraction method. Both methods go through the same code."""

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterable

from dictionary.normalise import normalise

Extractor = Callable[[str], tuple[str | None, str | None]]

MAX_ERRORS_KEPT = 8


@dataclass
class Scores:
    """Raw counters, plus the percentages we get from them."""

    sentences: int = 0
    correct_labels: int = 0
    expected_trips: int = 0
    correct_departures: int = 0
    correct_arrivals: int = 0
    correct_trips: int = 0
    clean: list[int] = field(default_factory=lambda: [0, 0])   # [correct, total]
    noisy: list[int] = field(default_factory=lambda: [0, 0])

    def as_percentages(self) -> dict[str, float]:
        trips = max(self.expected_trips, 1)
        return {
            "valid / invalid": 100 * self.correct_labels / max(self.sentences, 1),
            "departure": 100 * self.correct_departures / trips,
            "arrival": 100 * self.correct_arrivals / trips,
            "full trip": 100 * self.correct_trips / trips,
            "  clean sentences": 100 * self.clean[0] / max(self.clean[1], 1),
            "  noisy sentences": 100 * self.noisy[0] / max(self.noisy[1], 1),
        }


def score(extractor: Extractor, rows: Iterable[dict]) -> tuple[Scores, list]:
    """Run a method on the test set, return its scores and a few errors."""
    scores = Scores()
    errors: list[tuple[str, str, str, str | None, str | None]] = []

    for row in rows:
        scores.sentences += 1
        departure, arrival = extractor(row["text"])

        found_a_trip = bool(departure and arrival)
        if found_a_trip == (row["label"] == "VALID"):
            scores.correct_labels += 1

        if row["label"] != "VALID":
            continue

        scores.expected_trips += 1
        departure_ok = same_station(departure, row["departure"])
        arrival_ok = same_station(arrival, row["arrival"])
        scores.correct_departures += departure_ok
        scores.correct_arrivals += arrival_ok

        trip_ok = departure_ok and arrival_ok
        scores.correct_trips += trip_ok

        counter = scores.noisy if row["noisy"] == "1" else scores.clean
        counter[0] += trip_ok
        counter[1] += 1

        if not trip_ok and len(errors) < MAX_ERRORS_KEPT:
            errors.append((row["text"], row["departure"], row["arrival"],
                           departure, arrival))

    return scores, errors


def same_station(predicted: str | None, expected: str) -> bool:
    """Compare two names, ignoring case, accents and hyphens."""
    return normalise(predicted or "") == normalise(expected)


def load_test_set(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as file:
        return list(csv.DictReader(file))
