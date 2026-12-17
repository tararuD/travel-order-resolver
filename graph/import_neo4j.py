"""Load the stations and links into Neo4j. This empties the database first.

    python -m graph.import_neo4j
"""

import csv
from pathlib import Path

from graph.connection import DATABASE, PASSWORD, URI, open_connection

DATA = Path(__file__).resolve().parent / "data"
BATCH_SIZE = 5000

CREATE_STATIONS = """
UNWIND $batch AS row
MERGE (s:Station {uic: row.uic})
SET s.name = row.name,
    s.lat = toFloat(row.lat),
    s.lon = toFloat(row.lon)
"""

# Trains run both ways, so each link is written in both directions.
CREATE_LINKS = """
UNWIND $batch AS row
MATCH (a:Station {uic: row.uic_a})
MATCH (b:Station {uic: row.uic_b})
MERGE (a)-[l1:LINK]->(b)
  SET l1.duration = toFloat(row.duration_min),
      l1.train_types = row.train_types,
      l1.train_count = toInteger(row.train_count)
MERGE (b)-[l2:LINK]->(a)
  SET l2.duration = toFloat(row.duration_min),
      l2.train_types = row.train_types,
      l2.train_count = toInteger(row.train_count)
"""


def read_csv(name: str) -> list[dict]:
    with open(DATA / name, encoding="utf-8") as file:
        return list(csv.DictReader(file))


def run_in_batches(session, query: str, rows: list[dict]) -> None:
    for start in range(0, len(rows), BATCH_SIZE):
        session.run(query, batch=rows[start:start + BATCH_SIZE]).consume()


def main() -> None:
    if not PASSWORD:
        raise SystemExit("NEO4J_PASSWORD is missing. Copy .env.example to .env and fill it in.")

    driver = open_connection()
    print(f"Connected to {URI}, database {DATABASE}")

    with driver.session(database=DATABASE) as session:
        session.run("MATCH (n) DETACH DELETE n").consume()
        session.run("CREATE CONSTRAINT station_uic IF NOT EXISTS "
                    "FOR (s:Station) REQUIRE s.uic IS UNIQUE").consume()

        run_in_batches(session, CREATE_STATIONS, read_csv("stations.csv"))
        run_in_batches(session, CREATE_LINKS, read_csv("links.csv"))

        stations = session.run("MATCH (s:Station) RETURN count(s) AS n").single()["n"]
        links = session.run("MATCH ()-[l:LINK]->() RETURN count(l) AS n").single()["n"]
        print(f"{stations} stations and {links // 2} links imported")

        procedures = {row["name"] for row in
                      session.run("SHOW PROCEDURES YIELD name RETURN name")}
        if "apoc.algo.dijkstra" not in procedures:
            print("Warning: the APOC plugin is missing, find_route.py needs it.")

    driver.close()


if __name__ == "__main__":
    main()
