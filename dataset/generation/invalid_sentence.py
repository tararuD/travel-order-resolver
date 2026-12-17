"""Make a sentence with no trip in it, so the model learns to say no."""

import random

from dataset.generation import invalid_examples as examples
from dataset.generation.noise import apply_noise, draw_noise
from dataset.generation.sentence import INVALID, Sentence

# One-city sentences look the most like real requests, so there are more of them.
KINDS = {"one_city": 30, "off_topic": 25, "about_trains": 25, "gibberish": 20}


def make_invalid_sentence(
    places: list[str], noisy: bool, rng: random.Random
) -> Sentence:
    kind = rng.choices(list(KINDS), weights=list(KINDS.values()))[0]
    text = write_text(kind, places, rng)
    text, _, _ = apply_noise(text, "", "", draw_noise(noisy, rng))
    return Sentence(text, departure="", arrival="", label=INVALID, noisy=noisy)


def write_text(kind: str, places: list[str], rng: random.Random) -> str:
    if kind == "one_city":
        template = rng.choice(examples.ONE_CITY)
        return template.replace(examples.CITY_MARK, rng.choice(places))
    if kind == "off_topic":
        return rng.choice(examples.OFF_TOPIC)
    if kind == "about_trains":
        return rng.choice(examples.ABOUT_TRAINS)
    return " ".join(rng.choice(examples.GIBBERISH) for _ in range(rng.randint(2, 5)))
