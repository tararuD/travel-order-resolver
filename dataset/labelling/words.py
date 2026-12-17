import re

# Punctuation counts as a word: "Aix-en-Provence" gives five words.
WORD = re.compile(r"\w+|[^\w\s]")


def split_words(text: str) -> list[tuple[str, int, int]]:
    """Return each word with its start and end position in the text."""
    return [(match.group(), match.start(), match.end()) for match in WORD.finditer(text)]
