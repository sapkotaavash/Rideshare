"""
simulation/spatial_grid.py
----------------------------
Phase 5: the spatial index behind Grid Search.

Concept:
    Linear Search works off one flat list of every driver. Grid Search
    instead pre-sorts drivers into "buckets" based on which grid cell
    they fall into - implemented as a dict mapping (col, row) -> a
    Python list of the drivers currently in that cell.

    Why a dict for the cell lookup?
        We need "give me the bucket for cell (3, 7)" to be fast - O(1)
        average case, using Python's built-in hash map (dict). Comparing
        to a 2D list/array: a real city's populated area is huge but
        drivers are sparse, so most cells are empty. A dict only stores
        entries for cells that actually contain someone, instead of
        wasting memory on thousands of empty array slots.

    Building this index costs O(n) - every driver gets placed once. That
    cost is paid once, up front (see build_time_ms below), and every
    search afterwards only touches a handful of buckets near the query
    point - not the whole driver list. That's the entire performance
    story Grid Search exists to prove.
"""

import time

from utils.geometry import cell_coords_for_point
from utils import config as cfg


class SpatialGrid:
    def __init__(self, drivers, cell_size: int = cfg.GRID_CELL_SIZE):
        self.cell_size = cell_size
        self.cells: dict[tuple[int, int], list] = {}

        start = time.perf_counter()
        for driver in drivers:
            self._insert(driver)
        self.build_time_ms = (time.perf_counter() - start) * 1000

    def _insert(self, driver) -> None:
        cell = cell_coords_for_point(driver.x, driver.y, self.cell_size)
        if cell not in self.cells:
            self.cells[cell] = []
        self.cells[cell].append(driver)

    def get_bucket(self, col: int, row: int) -> list | None:
        """Returns the bucket at (col, row), or None if that cell has
        no drivers at all (very common - most of a sparse map is empty).
        Using .get() instead of [] avoids a KeyError for empty cells,
        which we expect constantly, not as an exceptional case."""
        return self.cells.get((col, row))

    def cell_for(self, x: float, y: float) -> tuple[int, int]:
        return cell_coords_for_point(x, y, self.cell_size)

    def occupied_cell_count(self) -> int:
        return len(self.cells)


if __name__ == "__main__":
    # Manual smoke test: python -m simulation.spatial_grid
    from simulation.generator import generate_random_drivers

    drivers = generate_random_drivers(500)
    grid = SpatialGrid(drivers, cell_size=50)

    print(f"500 drivers sorted into {grid.occupied_cell_count()} occupied cells")
    print(f"Build time: {grid.build_time_ms:.3f} ms")

    # Peek at one occupied cell to confirm the grid bucket contents.
    sample_cell = next(iter(grid.cells))
    bucket = grid.get_bucket(*sample_cell)
    print(f"Sample cell {sample_cell}: {bucket}")
