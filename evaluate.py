"""Compare the two methods on the same 5,000 test sentences.

    python evaluate.py
    python evaluate.py dictionary
"""

import sys

from dataset.config import OUTPUT
from scoring import Extractor, Scores, load_test_set, score

TEST_FILE = OUTPUT / "test.csv"


def dictionary_method() -> Extractor:
    from dictionary.extraction import extract_trip
    from dictionary.gazetteer import build_gazetteer

    gazetteer, longest_name = build_gazetteer()
    print(f"Dictionary: {len(gazetteer)} stations")
    return lambda text: extract_trip(text, gazetteer, longest_name)


def model_method() -> Extractor:
    from ner_model.prediction.extraction import ModelExtractor

    extractor = ModelExtractor()
    print(f"Model: {extractor.folder}")
    return extractor


METHODS = {"dictionary": dictionary_method, "model": model_method}


def show_scores(results: dict[str, Scores]) -> None:
    """Print one column per method."""
    percentages = {name: scores.as_percentages() for name, scores in results.items()}

    print(f"\n{'Measure':<22}" + "".join(f"{name:>12}" for name in results))
    for measure in next(iter(percentages.values())):
        values = "".join(f"{percentages[name][measure]:>11.1f}%" for name in results)
        print(f"{measure:<22}{values}")


def show_errors(name: str, errors: list) -> None:
    print(f"\nSome errors ({name})")
    for text, departure, arrival, found_departure, found_arrival in errors:
        print(f"  {text}")
        print(f"     expected: {departure} -> {arrival}")
        print(f"     found:    {found_departure} -> {found_arrival}")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    names = sys.argv[1:] or list(METHODS)
    unknown = [name for name in names if name not in METHODS]
    if unknown:
        raise SystemExit(f"Unknown method: {', '.join(unknown)}")
    if not TEST_FILE.exists():
        raise SystemExit("No test set yet. Run: python -m dataset.generate")

    rows = load_test_set(TEST_FILE)
    print(f"Test set: {len(rows)} sentences")

    results: dict[str, Scores] = {}
    errors: dict[str, list] = {}
    for name in names:
        results[name], errors[name] = score(METHODS[name](), rows)

    show_scores(results)
    for name in names:
        show_errors(name, errors[name])


if __name__ == "__main__":
    main()
