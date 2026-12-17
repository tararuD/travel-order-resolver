"""Find the known stations in a sentence already split into words."""

import re

from dictionary.gazetteer import Gazetteer

SPACES = re.compile(r"\s+")

FoundStation = tuple[int, str]   # (rank of the first word, official name)


def find_stations(
    words: list[str], gazetteer: Gazetteer, longest_name: int
) -> list[FoundStation]:
    """Return the stations in the order they appear."""
    found: list[FoundStation] = []
    rank = 0

    while rank < len(words):
        length = longest_match(words, rank, gazetteer, longest_name)
        if length is None:
            rank += 1
            continue
        found.append((rank, gazetteer[join(words[rank:rank + length])]))
        rank += length

    return found


def longest_match(
    words: list[str], start: int, gazetteer: Gazetteer, longest_name: int
) -> int | None:
    """Try long names first, so "Saint Germain en Laye" beats "Saint Germain"."""
    remaining = len(words) - start
    for length in range(min(longest_name, remaining), 0, -1):
        if join(words[start:start + length]) in gazetteer:
            return length
    return None


def join(words: list[str]) -> str:
    return SPACES.sub(" ", " ".join(words)).strip()
