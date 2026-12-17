"""Turn the SNCF timetables (GTFS files) into stations.csv and links.csv.

    python -m graph.build_graph_data

The GTFS files go in graph/data/gtfs/.
"""

import csv
import re
from collections import defaultdict
from itertools import groupby
from pathlib import Path
from typing import Iterator

DATA = Path(__file__).resolve().parent / "data"
GTFS = DATA / "gtfs"

RAIL = "2"
STATION = "1"
FRANCE = "87"

UIC_CODE = re.compile(r"(\d{6,})$")
TRAIN_TYPE = re.compile(r"^(?:StopPoint|StopArea):OCE(.*?)-?\d{6,}$")


def read_gtfs(name: str) -> Iterator[dict]:
    with open(GTFS / name, encoding="utf-8") as file:
        yield from csv.DictReader(file)


def uic_of(stop_id: str) -> str | None:
    match = UIC_CODE.search(stop_id)
    return match.group(1) if match else None


def train_type(stop_id: str) -> str:
    match = TRAIN_TYPE.match(stop_id)
    return (match.group(1).strip() if match else "") or "OTHER"


def to_minutes(time: str) -> float | None:
    """GTFS goes past 24:00 for night trains, so datetime cannot read it."""
    try:
        hours, minutes, seconds = time.split(":")
        return int(hours) * 60 + int(minutes) + int(seconds) / 60
    except ValueError:
        return None


def load_rail_trips() -> set[str]:
    """Drop buses and trams."""
    routes = {row["route_id"] for row in read_gtfs("routes.txt")
              if row["route_type"] == RAIL}
    return {row["trip_id"] for row in read_gtfs("trips.txt")
            if row["route_id"] in routes}


def load_stations() -> tuple[dict[str, dict], dict[str, str]]:
    """Return the French stations, and the station each platform belongs to."""
    stops = list(read_gtfs("stops.txt"))
    stations: dict[str, dict] = {}
    station_of: dict[str, str] = {}

    for stop in stops:
        uic = uic_of(stop["stop_id"])
        if stop["location_type"] == STATION and uic and uic.startswith(FRANCE):
            stations[uic] = {"name": stop["stop_name"],
                             "lat": float(stop["stop_lat"]),
                             "lon": float(stop["stop_lon"])}
            station_of[stop["stop_id"]] = uic

    for stop in stops:
        if stop["location_type"] != STATION:
            uic = uic_of(stop.get("parent_station") or "") or uic_of(stop["stop_id"])
            if uic in stations:
                station_of[stop["stop_id"]] = uic

    return stations, station_of


def build_links(rail_trips: set[str], station_of: dict[str, str]) -> dict:
    """Link each pair of consecutive stations, keeping the fastest train."""
    links: dict[tuple[str, str], dict] = {}

    for trip_id, rows in groupby(read_gtfs("stop_times.txt"), lambda row: row["trip_id"]):
        if trip_id not in rail_trips:
            continue
        stops = sorted(rows, key=lambda row: int(row["stop_sequence"]))

        for current, following in zip(stops, stops[1:]):
            ids = current["stop_id"], following["stop_id"]
            # Some rail routes also have replacement buses.
            if any("OCECar" in stop_id for stop_id in ids):
                continue

            start, end = (station_of.get(stop_id) for stop_id in ids)
            if not start or not end or start == end:
                continue

            departure = to_minutes(current["departure_time"])
            arrival = to_minutes(following["arrival_time"])
            if departure is None or arrival is None or arrival < departure:
                continue
            duration = max(arrival - departure, 1.0)

            pair = (start, end) if start < end else (end, start)
            link = links.setdefault(pair, {"duration": duration, "types": set(), "trains": 0})
            link["duration"] = min(link["duration"], duration)
            link["types"].add(train_type(ids[0]))
            link["trains"] += 1

    return links


def write_csv(name: str, header: list[str], rows: list[list]) -> None:
    with open(DATA / name, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(rows)
    print(f"{len(rows)} rows written to {name}")


def main() -> None:
    if not GTFS.exists():
        raise SystemExit(f"Put the SNCF GTFS files in {GTFS} first.")

    stations, station_of = load_stations()
    links = build_links(load_rail_trips(), station_of)

    used = sorted({uic for pair in links for uic in pair})
    write_csv("stations.csv", ["uic", "name", "lat", "lon"],
              [[uic, *stations[uic].values()] for uic in used])
    write_csv(
        "links.csv",
        ["uic_a", "uic_b", "name_a", "name_b", "duration_min", "train_types", "train_count"],
        [[a, b, stations[a]["name"], stations[b]["name"], round(link["duration"], 1),
          "|".join(sorted(link["types"])), link["trains"]]
         for (a, b), link in sorted(links.items())],
    )


if __name__ == "__main__":
    main()
