"""The list of known stations, from normalised name to official name."""

from dataset.loading.places import all_places
from dictionary.normalise import normalise

Gazetteer = dict[str, str]


def build_gazetteer() -> tuple[Gazetteer, int]:
    """Return the gazetteer and the word count of its longest name."""
    gazetteer: Gazetteer = {}
    longest_name = 1

    for official_name in all_places():
        key = normalise(official_name)
        if not key:
            continue
        gazetteer[key] = official_name
        longest_name = max(longest_name, len(key.split()))

    return gazetteer, longest_name
