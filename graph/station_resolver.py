"""Match free text with a real station: "lill" becomes "Lille Flandres"."""

import difflib

from dictionary.normalise import normalise

FULL_NAME_CUTOFF = 0.82
CITY_CUTOFF = 0.78
MAX_CANDIDATES = 3

Station = tuple[str | None, str | None]   # (UIC code, official name)


class StationResolver:
    def __init__(self, names: dict[str, str], traffic: dict[str, int]) -> None:
        """`names` and `traffic` (number of trains) are both indexed by UIC code."""
        self.names = names
        self.traffic = traffic

        self.by_full_name: dict[str, list[str]] = {}
        self.by_city: dict[str, list[str]] = {}
        for uic, name in names.items():
            key = normalise(name)
            self.by_full_name.setdefault(key, []).append(uic)
            self.by_city.setdefault(key.split(" ")[0], []).append(uic)

    def resolve(self, text: str | None) -> Station:
        """Try five searches, from strict to tolerant, and stop at the first match."""
        if not text:
            return None, None
        key = normalise(text)
        city = key.split(" ")[0]

        matches = (
            self.by_full_name.get(key)
            or self.by_city.get(key)
            or self.starting_with(key)
            or self.similar(key, self.by_full_name, FULL_NAME_CUTOFF)
            or self.similar(city, self.by_city, CITY_CUTOFF)
        )
        return self.busiest(matches) if matches else (None, None)

    def starting_with(self, key: str) -> list[str]:
        return [uic for name, uics in self.by_full_name.items()
                if name.startswith(key) for uic in uics]

    @staticmethod
    def similar(key: str, index: dict[str, list[str]], cutoff: float) -> list[str]:
        """Catch typos by comparing the spelling."""
        names = difflib.get_close_matches(key, index, n=MAX_CANDIDATES, cutoff=cutoff)
        return [uic for name in names for uic in index[name]]

    def busiest(self, uics: list[str]) -> Station:
        """"Marseille" matches four stations, keep the one with the most trains."""
        uic = max(uics, key=lambda candidate: self.traffic.get(candidate, 0))
        return uic, self.names[uic]
