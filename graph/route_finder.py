"""Find the fastest route between two stations with Dijkstra, run inside Neo4j."""

from graph.connection import DATABASE, open_connection
from graph.station_resolver import StationResolver

SHORTEST_PATH = """
MATCH (a:Station {uic: $departure}), (b:Station {uic: $arrival})
CALL apoc.algo.dijkstra(a, b, 'LINK', 'duration') YIELD path, weight
RETURN weight AS duration, [n IN nodes(path) | n.name] AS stops
"""

STATIONS = "MATCH (s:Station) RETURN s.uic AS uic, s.name AS name"

TRAFFIC = """
MATCH (s:Station)-[l:LINK]->()
RETURN s.uic AS uic, sum(l.train_count) AS trains
"""


class RouteFinder:
    """Load the stations once, then answer each trip."""

    def __init__(self) -> None:
        self.driver = open_connection()
        with self.driver.session(database=DATABASE) as session:
            names = {row["uic"]: row["name"] for row in session.run(STATIONS)}
            traffic = {row["uic"]: row["trains"] for row in session.run(TRAFFIC)}
        self.resolver = StationResolver(names, traffic)

    def close(self) -> None:
        self.driver.close()

    def find(self, departure: str, arrival: str) -> dict:
        """Return the route, or a dict with an "error" message."""
        departure_uic, departure_name = self.resolver.resolve(departure)
        arrival_uic, arrival_name = self.resolver.resolve(arrival)

        if not departure_uic:
            return {"error": f"unknown departure station: '{departure}'"}
        if not arrival_uic:
            return {"error": f"unknown arrival station: '{arrival}'"}
        if departure_uic == arrival_uic:
            return {"error": "departure and arrival are the same"}

        route = self.shortest_path(departure_uic, arrival_uic)
        if route is None:
            return {"error": f"no route between {departure_name} and {arrival_name}"}
        return route | {"departure": departure_name, "arrival": arrival_name}

    def shortest_path(self, departure_uic: str, arrival_uic: str) -> dict | None:
        """None when the stations are not linked, some small lines are isolated."""
        with self.driver.session(database=DATABASE) as session:
            result = session.run(
                SHORTEST_PATH, departure=departure_uic, arrival=arrival_uic
            ).single()
        return dict(result) if result else None
