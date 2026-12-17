"""French words found right before a station, already normalised."""

DEPARTURE_WORDS: set[str] = {
    "de", "depuis", "du", "partant", "partance", "depart", "d",
}

ARRIVAL_WORDS: set[str] = {
    "a", "vers", "pour", "destination", "direction", "jusqu", "arrivee",
}


def announces_departure(word: str) -> bool:
    return word in DEPARTURE_WORDS


def announces_arrival(word: str) -> bool:
    return word in ARRIVAL_WORDS
