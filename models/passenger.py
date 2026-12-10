"""
models/passenger.py
--------------------
A Passenger is just a request origin: a point on the map where the user
clicked. Kept minimal on purpose — it exists so that "the point we're
searching from" is a named, typed concept rather than a bare (x, y) tuple
passed around everywhere.
"""

from dataclasses import dataclass


@dataclass
class Passenger:
    x: float
    y: float

    def position(self) -> tuple[float, float]:
        return (self.x, self.y)

    def __repr__(self) -> str:
        return f"Passenger(pos=({self.x:.1f}, {self.y:.1f}))"
