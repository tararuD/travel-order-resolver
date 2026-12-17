"""Make clean sentences look like what people really type."""

import random
from dataclasses import dataclass

from dataset.generation.typos import remove_accents


@dataclass(frozen=True)
class Noise:
    """What will be changed in a sentence."""

    lowercase: bool = False
    no_accents: bool = False
    no_hyphens: bool = False
    no_final_punctuation: bool = False
    station_typos: bool = False
    link_word_typos: bool = False


def draw_noise(noisy: bool, rng: random.Random) -> Noise:
    """Pick the changes at random."""
    no_final_punctuation = rng.random() < 0.35
    if not noisy:
        return Noise(no_final_punctuation=no_final_punctuation)

    return Noise(
        no_final_punctuation=no_final_punctuation,
        lowercase=rng.random() < 0.70,
        no_accents=rng.random() < 0.60,
        no_hyphens=rng.random() < 0.50,
        station_typos=rng.random() < 0.50,
        link_word_typos=rng.random() < 0.75,
    )


def apply_noise(
    text: str, departure: str, arrival: str, noise: Noise
) -> tuple[str, str, str]:
    """Change the text and the stations together, so they still match."""
    if noise.lowercase:
        text, departure, arrival = text.lower(), departure.lower(), arrival.lower()

    if noise.no_accents:
        text = remove_accents(text)
        departure = remove_accents(departure)
        arrival = remove_accents(arrival)

    if noise.no_hyphens:
        text = text.replace("-", " ")
        departure = departure.replace("-", " ")
        arrival = arrival.replace("-", " ")

    if noise.no_final_punctuation:
        text = text.rstrip(" .?!")

    return text, departure, arrival
