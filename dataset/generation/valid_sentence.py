"""Make a real travel request by filling a template with two stations."""

import random

from dataset.generation.noise import apply_noise, draw_noise
from dataset.generation.sentence import VALID, Sentence
from dataset.generation.typos import add_typo, add_typos_to_link_words
from dataset.loading.templates import ARRIVAL_MARK, DEPARTURE_MARK, VIA_MARK

MAX_TRIES = 10


def make_valid_sentence(
    places: list[str], templates: list[str], noisy: bool, rng: random.Random
) -> Sentence:
    clean_departure, clean_arrival = draw_two_stations(places, rng)
    template = rng.choice(templates)
    noise = draw_noise(noisy, rng)

    departure, arrival = clean_departure, clean_arrival
    if noise.station_typos:
        departure = add_typo(departure, rng)
        arrival = add_typo(arrival, rng)

    if noise.link_word_typos:
        template = add_typos_to_link_words(template, rng)

    template = fill_via_station(template, departure, arrival, places, rng)
    text = fill(template, departure, arrival)
    text, departure, arrival = apply_noise(text, departure, arrival, noise)

    # The labels need the exact station names, so fall back to the clean version.
    if departure not in text or arrival not in text:
        text = fill(template, clean_departure, clean_arrival)
        return Sentence(text, clean_departure, clean_arrival, VALID, noisy=False)

    return Sentence(text, departure, arrival, VALID, noisy)


def fill(template: str, departure: str, arrival: str) -> str:
    return template.replace(DEPARTURE_MARK, departure).replace(ARRIVAL_MARK, arrival)


def draw_two_stations(places: list[str], rng: random.Random) -> tuple[str, str]:
    """Avoid pairs like "Saint-Sulpice" and "Saint-Sulpice-Laurière"."""
    for _ in range(MAX_TRIES):
        departure, arrival = rng.sample(places, 2)
        if not one_contains_the_other(departure, arrival):
            break
    return departure, arrival


def fill_via_station(
    template: str, departure: str, arrival: str, places: list[str], rng: random.Random
) -> str:
    """Add a third station the model must learn to ignore."""
    if VIA_MARK not in template:
        return template

    for _ in range(MAX_TRIES):
        via = rng.choice(places)
        if not (one_contains_the_other(via, departure)
                or one_contains_the_other(via, arrival)):
            break
    return template.replace(VIA_MARK, via)


def one_contains_the_other(first: str, second: str) -> bool:
    first, second = first.lower(), second.lower()
    return first in second or second in first
