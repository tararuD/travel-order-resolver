"""Load the station and city names used in the sentences."""

import csv
from pathlib import Path

from dataset.config import SOURCES


def load_stations(path: Path = SOURCES / "gares-de-voyageurs.csv") -> set[str]:
    """Passenger stations, from the SNCF open data."""
    with open(path, encoding="utf-8-sig") as file:
        names = {(row["nom"] or "").strip() for row in csv.DictReader(file, delimiter=";")}
    return names - {""}


def load_towns(path: Path = SOURCES / "liste-des-gares.csv") -> set[str]:
    """Towns with passenger trains. About half the file is freight only."""
    names: set[str] = set()
    with open(path, encoding="utf-8-sig") as file:
        for row in csv.DictReader(file, delimiter=";"):
            has_passengers = (row["voyageurs"] or "").strip().upper() == "O"
            town = (row["commune"] or "").strip()
            if has_passengers and town:
                names.add(town.title())
    return names


def load_cities(path: Path = SOURCES / "cities.csv") -> set[str]:
    """A short list of extra cities."""
    with open(path, encoding="utf-8-sig") as file:
        names = {(row["city"] or "").strip() for row in csv.DictReader(file)}
    return names - {""}


def all_places() -> list[str]:
    """Merge the three sources and drop unusable names."""
    names = load_stations() | load_towns() | load_cities()
    return sorted(name for name in names if len(name) >= 2 and not name.isdigit())
