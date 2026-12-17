"""First method: find the trip with a list of stations and a few rules.

It learns nothing and serves as the baseline the model has to beat.
"""

import spacy

from dictionary.clue_words import announces_arrival, announces_departure
from dictionary.gazetteer import Gazetteer
from dictionary.matching import FoundStation, find_stations
from dictionary.normalise import normalise

tokenizer = spacy.blank("fr")


def extract_trip(
    text: str, gazetteer: Gazetteer, longest_name: int
) -> tuple[str | None, str | None]:
    """Return (departure, arrival), or (None, None) if there is no trip."""
    words = [normalise(token.text) for token in tokenizer(text)]

    stations = find_stations(words, gazetteer, longest_name)
    if len(stations) < 2:
        return None, None

    departure, arrival = read_clue_words(stations, words)
    return fill_gaps(departure, arrival, stations)


def read_clue_words(
    stations: list[FoundStation], words: list[str]
) -> tuple[str | None, str | None]:
    """Give each station a role from the word just before it."""
    departure = arrival = None
    for rank, name in stations:
        previous_word = words[rank - 1] if rank > 0 else ""
        if departure is None and announces_departure(previous_word):
            departure = name
        elif arrival is None and announces_arrival(previous_word):
            arrival = name
    return departure, arrival


def fill_gaps(
    departure: str | None, arrival: str | None, stations: list[FoundStation]
) -> tuple[str | None, str | None]:
    """Without a clue, assume the departure comes first."""
    names = [name for _rank, name in stations]

    if departure is None and arrival is None:
        return names[0], names[1]
    if departure is None:
        return next((name for name in names if name != arrival), None), arrival
    if arrival is None:
        return departure, next((name for name in names if name != departure), None)
    return departure, arrival
