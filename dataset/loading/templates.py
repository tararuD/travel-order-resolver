"""Load the templates, sentences with blanks for the station names."""

import csv
from pathlib import Path

from dataset.config import SOURCES

DEPARTURE_MARK = "{start_station}"
ARRIVAL_MARK = "{end_station}"
VIA_MARK = "{via_station}"

FILES = ("templates.csv", "templates_extra.csv", "templates_combi.csv")


def load_templates() -> list[str]:
    return [template for name in FILES for template in read_file(SOURCES / name)]


def read_file(path: Path) -> list[str]:
    """Keep only the templates with both a departure and an arrival."""
    kept: list[str] = []
    with open(path, encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            text = (row["text"] or "").strip().lstrip("- ").strip()
            if DEPARTURE_MARK in text and ARRIVAL_MARK in text:
                kept.append(text)
    return kept


def count_per_file() -> dict[str, int]:
    return {name: len(read_file(SOURCES / name)) for name in FILES}
