
from dataclasses import dataclass, field
from models.driver import Driver


@dataclass
class SearchResult:
    algorithm_name: str                # e.g. "Linear Search", "Grid Search"
    nearest_driver: Driver | None       # None if no available driver found
    distance: float | None             # straight-line distance to nearest_driver
    drivers_checked: int               # how many drivers the algorithm examined
    execution_time_ms: float           # wall-clock time taken, in milliseconds
    big_o_complexity: str              # human-readable theoretical complexity

    # Ordered list of driver IDs examined, in the order they were examined.
    # Not used for the numeric comparison — used later by the animation code
    # to replay "which driver got highlighted, and when".
    checked_driver_ids: list[int] = field(default_factory=list)

    # For grid-based algorithms: which (col, row) cells were searched, in
    # order. Empty for Linear Search. Kept here (rather than a subclass)
    # so the UI can check `if result.checked_cells:` without needing to
    # know which algorithm produced the result.
    checked_cells: list[tuple[int, int]] = field(default_factory=list)

    # For Spatial Grid Search: available drivers inside the proven safe
    # radius, ordered nearest-to-farthest by the queue.
    safe_radius_driver_queue: list[tuple[Driver, float]] = field(default_factory=list)

    def summary(self) -> str:
        """Human-readable one-liner, handy for quick debugging/printing."""
        if self.nearest_driver is None:
            return f"[{self.algorithm_name}] No available driver found. Checked {self.drivers_checked} drivers in {self.execution_time_ms:.3f} ms."
        return (
            f"[{self.algorithm_name}] Nearest: Driver #{self.nearest_driver.driver_id} "
            f"at distance {self.distance:.1f}px | checked {self.drivers_checked} drivers "
            f"| {self.execution_time_ms:.3f} ms | {self.big_o_complexity}"
        )
