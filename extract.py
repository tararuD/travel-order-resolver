"""Find the departure and arrival in each sentence of a file.

    python extract.py sentences.txt
    python extract.py sentences.txt --method dictionary
"""

import argparse

from line_io import read_lines, split_id_and_sentence, write_lines
from scoring import Extractor


def choose_method(name: str, model_dir: str | None) -> Extractor:
    """Return the extraction function for the chosen method."""
    if name == "dictionary":
        from dictionary.extraction import extract_trip
        from dictionary.gazetteer import build_gazetteer

        gazetteer, longest_name = build_gazetteer()
        return lambda text: extract_trip(text, gazetteer, longest_name)

    from ner_model.prediction.extraction import ModelExtractor

    return ModelExtractor(model_dir)


def main() -> None:
    args = parse_args()
    extract = choose_method(args.method, args.model_dir)

    results = []
    for rank, line in enumerate(read_lines(args.source), start=1):
        line_id, sentence = split_id_and_sentence(line)
        line_id = line_id or str(rank)
        departure, arrival = extract(sentence)
        results.append(
            f"{line_id},{departure},{arrival}" if departure and arrival
            else f"{line_id},INVALID"
        )

    write_lines(results, args.output)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extract the departure and arrival")
    parser.add_argument("source", help="file, URL, or '-' for stdin")
    parser.add_argument("--method", choices=["model", "dictionary"], default="model")
    parser.add_argument("--model-dir", default=None)
    parser.add_argument("-o", "--output", help="output file (default: screen)")
    return parser.parse_args()


if __name__ == "__main__":
    main()
