import re
import unicodedata

SPACES = re.compile(r"\s+")


def normalise(text: str) -> str:
    """Make names comparable: "AIX-EN-PROVENCE" becomes "aix en provence"."""
    decomposed = unicodedata.normalize("NFKD", text)
    without_accents = "".join(c for c in decomposed if not unicodedata.combining(c))
    flat = without_accents.lower().replace("-", " ").replace("'", " ")
    return SPACES.sub(" ", flat).strip()
