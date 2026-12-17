"""Combine phrases into templates, so the model sees every mix of clue words.

    python -m dataset.loading.build_templates
"""

import csv
import random

from dataset.config import SOURCES
from dataset.loading import template_parts as parts
from dataset.loading.templates import ARRIVAL_MARK, DEPARTURE_MARK

SEED = 7


def all_combinations() -> set[str]:
    """Mix every start with every arrival clue and departure clue."""
    templates: set[str] = set()

    for start in parts.STARTS_WITH_PREPOSITION:
        for arrival_clue in parts.ARRIVAL_CLUES:
            for departure_clue in parts.DEPARTURE_CLUES:
                templates |= both_orders(
                    start, f"{arrival_clue} {ARRIVAL_MARK}",
                    f"{departure_clue} {DEPARTURE_MARK}")

    for start in parts.STARTS_WITHOUT_PREPOSITION:
        for departure_clue in parts.DEPARTURE_CLUES:
            templates |= both_orders(
                start, ARRIVAL_MARK, f"{departure_clue} {DEPARTURE_MARK}")

    for start in parts.STARTS_WITHOUT_VERB:
        for arrival_clue in parts.ARRIVAL_CLUES_AFTER_NOUN:
            for departure_clue in parts.DEPARTURE_CLUES:
                templates |= both_orders(
                    start, f"{arrival_clue} {ARRIVAL_MARK}",
                    f"{departure_clue} {DEPARTURE_MARK}")

    for start in parts.BARE_FORMS:
        templates.add(f"{start} {DEPARTURE_MARK} {ARRIVAL_MARK}".strip())
        templates.add(f"{start} {DEPARTURE_MARK} - {ARRIVAL_MARK}".strip())

    return templates


def both_orders(start: str, arrival: str, departure: str) -> set[str]:
    """Write both orders, so the model cannot rely on which city comes first."""
    return {
        f"{start} {departure} {arrival}".strip(),
        f"{start} {arrival} {departure}".strip(),
    }


def dress_up(template: str, rng: random.Random) -> str:
    """Add a random capital letter, ending and punctuation."""
    if rng.random() < 0.5:
        template = template[0].upper() + template[1:]
    return template + rng.choice(parts.ENDINGS) + rng.choice(parts.PUNCTUATION)


def main() -> None:
    rng = random.Random(SEED)
    templates = [dress_up(template, rng) for template in sorted(all_combinations())]

    path = SOURCES / "templates_combi.csv"
    with open(path, "w", newline="", encoding="utf-8") as file:
        # Quotes everywhere, or a comma in a sentence would cut it in two.
        writer = csv.writer(file, quoting=csv.QUOTE_ALL)
        writer.writerow(["text"])
        writer.writerows([template] for template in templates)

    print(f"{len(templates)} templates written to {path.name}")


if __name__ == "__main__":
    main()
