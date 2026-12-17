from dataset.labelling.schema import ARRIVAL, DEPARTURE, OUTSIDE, label_for
from dataset.labelling.spans import Span, choose_spans, overlap
from dataset.labelling.words import split_words


def label_sentence(
    text: str, departure: str, arrival: str
) -> tuple[list[str], list[str]]:
    """Return the words of a sentence and one BIO label per word."""
    words = split_words(text)
    labels = [OUTSIDE] * len(words)

    departure_span, arrival_span = choose_spans(text, departure, arrival)
    mark_station(words, labels, departure_span, DEPARTURE)
    mark_station(words, labels, arrival_span, ARRIVAL)

    return [word for word, _start, _end in words], labels


def mark_station(
    words: list[tuple[str, int, int]], labels: list[str], span: Span | None, role: str
) -> None:
    """Label, in place, the words covered by a station."""
    if span is None:
        return

    first_word = True
    for rank, (_word, start, end) in enumerate(words):
        if overlap((start, end), span):
            labels[rank] = label_for(role, first_word)
            first_word = False
