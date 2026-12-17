"""Compute the train route for each trip found by extract.py. Needs Neo4j.

    python extract.py sentences.txt | python find_route.py -
    python find_route.py trips.txt --details
"""

import argparse

from graph.route_finder import RouteFinder
from line_io import read_lines, write_lines

EXPECTED_FIELDS = 3


def main() -> None:
    args = parse_args()
    trips = read_lines(args.source)
    finder = connect()

    results: list[str] = []
    for line in trips:
        results += process_line(line, finder, args.details)

    finder.close()
    write_lines(results, args.output)


def process_line(line: str, finder: RouteFinder, with_details: bool) -> list[str]:
    """Turn one trip into its route, or NO_ROUTE / INVALID."""
    fields = [field.strip() for field in line.split(",")]
    line_id = fields[0]

    if len(fields) < EXPECTED_FIELDS or fields[1].upper() == "INVALID":
        return [f"{line_id},INVALID"]

    route = finder.find(departure=fields[1], arrival=fields[2])

    if "error" in route:
        lines = [f"{line_id},NO_ROUTE"]
        if with_details:
            lines.append(f"    # {route['error']}")
        return lines

    stops = route["stops"]
    lines = [f"{line_id}," + ",".join(stops)]
    if with_details:
        lines.append(f"    # {route['departure']} -> {route['arrival']}: "
                     f"{route['duration']:.0f} min, {len(stops)} stations")
    return lines


def connect() -> RouteFinder:
    """Open Neo4j, or explain what to check if it does not answer."""
    try:
        return RouteFinder()
    except Exception as error:
        raise SystemExit(
            "Cannot reach Neo4j.\n"
            "  1. start the database\n"
            "  2. check the NEO4J_ values in .env\n"
            f"  (detail: {type(error).__name__})"
        )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train route with Dijkstra")
    parser.add_argument("source", help="file of trips, or '-' for stdin")
    parser.add_argument("-o", "--output", help="output file (default: screen)")
    parser.add_argument("--details", action="store_true",
                        help="show the duration and the number of stations")
    return parser.parse_args()


if __name__ == "__main__":
    main()
