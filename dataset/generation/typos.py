import random
import unicodedata

MIN_LENGTH = 4
ALPHABET = "abcdefghijklmnopqrstuvwxyz"


def remove_accents(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(c for c in decomposed if not unicodedata.combining(c))


def add_typo(word: str, rng: random.Random) -> str:
    """Swap, drop, double or replace one letter. Short words are left alone."""
    if len(word) < MIN_LENGTH:
        return word

    i = rng.randrange(1, len(word) - 1)
    kind = rng.choice(["swap", "drop", "double", "replace"])

    if kind == "swap":
        damaged = word[:i] + word[i + 1] + word[i] + word[i + 2:]
    elif kind == "drop":
        damaged = word[:i] + word[i + 1:]
    elif kind == "double":
        damaged = word[:i] + word[i] + word[i:]
    else:
        damaged = word[:i] + rng.choice(ALPHABET) + word[i + 1:]

    return damaged.strip() or word


def add_typos_to_link_words(template: str, rng: random.Random) -> str:
    """Damage some words of a template, never the station marks."""
    words = []
    for word in template.split(" "):
        if "{" in word or len(word) < MIN_LENGTH or rng.random() > 0.45:
            words.append(word)
        else:
            words.append(add_typo(word, rng))
    return " ".join(words)
