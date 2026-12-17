"""Find where a station name sits in a sentence."""

Span = tuple[int, int]   # (start, end) in characters


def find_spans(text: str, station: str) -> list[Span]:
    """Return every place where the name appears as a whole word."""
    if not station:
        return []

    spans: list[Span] = []
    start = text.find(station)
    while start >= 0:
        end = start + len(station)
        if is_whole_word(text, start, end):
            spans.append((start, end))
        start = text.find(station, start + 1)
    return spans


def is_whole_word(text: str, start: int, end: int) -> bool:
    """The station "Eu" must not match inside "Bailleul"."""
    free_before = start == 0 or not text[start - 1].isalnum()
    free_after = end >= len(text) or not text[end].isalnum()
    return free_before and free_after


def choose_spans(
    text: str, departure: str, arrival: str
) -> tuple[Span | None, Span | None]:
    """Pick one span per station, without overlap when possible."""
    departure_spans = find_spans(text, departure)
    arrival_spans = find_spans(text, arrival)

    for departure_span in departure_spans:
        for arrival_span in arrival_spans:
            if not overlap(departure_span, arrival_span):
                return departure_span, arrival_span

    return (
        departure_spans[0] if departure_spans else None,
        arrival_spans[0] if arrival_spans else None,
    )


def overlap(first: Span, second: Span) -> bool:
    return first[0] < second[1] and second[0] < first[1]
