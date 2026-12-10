"""
models/driver.py
-----------------
Defines the Driver entity — the fundamental unit our search algorithms
operate on. Kept deliberately "dumb" (few behaviors, mostly data) so that
searching/matching logic lives in algorithms/, not here. This separation
is what lets us swap Linear Search for Grid Search later without touching
this file at all.
"""

from dataclasses import dataclass
from enum import Enum
import itertools


class DriverStatus(Enum):
    """
    Using an Enum instead of raw strings ("available", "busy") prevents
    typos like "Avaliable" from silently breaking matching logic, and
    gives us IDE autocomplete + type safety.
    """
    AVAILABLE = "AVAILABLE"
    BUSY = "BUSY"
    OFFLINE = "OFFLINE"


class _IdGenerator:
    """Simple monotonically increasing ID source, so every Driver gets a
    unique, human-readable ID (Driver #0, #1, #2, ...) without us having
    to track a counter manually at every call site."""
    _counter = itertools.count(1)

    @classmethod
    def next_id(cls) -> int:
        return next(cls._counter)

    @classmethod
    def reset(cls):
        cls._counter = itertools.count(1)


@dataclass
class Driver:
    """
    A single driver on the map.

    Attributes:
        driver_id: unique identifier (auto-assigned if not provided)
        x, y:      current position in map pixel-coordinates
        status:    AVAILABLE / BUSY / OFFLINE
    """
    x: float
    y: float
    status: DriverStatus = DriverStatus.AVAILABLE
    driver_id: int = None  # assigned in __post_init__ if not explicitly set

    def __post_init__(self):
        if self.driver_id is None:
            self.driver_id = _IdGenerator.next_id()

    def is_available(self) -> bool:
        """Only AVAILABLE drivers are eligible for matching — every search
        algorithm should filter on this rather than re-implementing the
        check inline."""
        return self.status == DriverStatus.AVAILABLE

    def set_status(self, status: DriverStatus) -> None:
        self.status = status

    def position(self) -> tuple[float, float]:
        return (self.x, self.y)

    def __repr__(self) -> str:
        return f"Driver(#{self.driver_id}, pos=({self.x:.1f}, {self.y:.1f}), status={self.status.value})"

