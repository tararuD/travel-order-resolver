"""The five BIO labels. B starts a station, I continues it, O is anything else."""

DEPARTURE = "DEP"
ARRIVAL = "DEST"

OUTSIDE = "O"
DEPARTURE_START = "B-DEP"
DEPARTURE_NEXT = "I-DEP"
ARRIVAL_START = "B-DEST"
ARRIVAL_NEXT = "I-DEST"

LABELS: list[str] = [
    OUTSIDE,
    DEPARTURE_START, DEPARTURE_NEXT,
    ARRIVAL_START, ARRIVAL_NEXT,
]

ID_BY_LABEL: dict[str, int] = {label: rank for rank, label in enumerate(LABELS)}
LABEL_BY_ID: dict[int, str] = dict(enumerate(LABELS))


def label_for(role: str, first_word: bool) -> str:
    return ("B-" if first_word else "I-") + role
