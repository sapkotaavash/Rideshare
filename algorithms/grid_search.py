import math
import time

from models.passenger import Passenger
from simulation.spatial_grid import SpatialGrid
from utils.driver_queue import DriverQueue
from utils.geometry import squared_distance
from algorithms.search_result import SearchResult


def _cells_in_ring(center_col: int, center_row: int, ring: int) -> list[tuple[int, int]]:
   
    if ring == 0:
        return [(center_col, center_row)]

    cells = []
    for dc in range(-ring, ring + 1):
        cells.append((center_col + dc, center_row - ring))
        cells.append((center_col + dc, center_row + ring))
    for dr in range(-ring + 1, ring):
        cells.append((center_col - ring, center_row + dr))
        cells.append((center_col + ring, center_row + dr))
    return cells


def _max_needed_ring(grid: SpatialGrid, center_col: int, center_row: int) -> int:
   
    if not grid.cells:
        return -1
    return max(
        max(abs(col - center_col), abs(row - center_row))
        for (col, row) in grid.cells.keys()
    )


def grid_search_nearest(grid: SpatialGrid, passenger: Passenger) -> SearchResult:
    
    start_time = time.perf_counter()

    cell_size = grid.cell_size
    pc_col, pc_row = grid.cell_for(passenger.x, passenger.y)

    best_driver = None
    best_sq_distance = float("inf")
    checked_ids: list[int] = []
    checked_cells: list[tuple[int, int]] = []
    drivers_checked = 0
    final_safe_radius = None

    max_ring = _max_needed_ring(grid, pc_col, pc_row)
    ring = 0

    while ring <= max_ring:
        for (col, row) in _cells_in_ring(pc_col, pc_row, ring):
            checked_cells.append((col, row))
            bucket = grid.get_bucket(col, row)
            if bucket is None:
                continue

            for driver in bucket:
                drivers_checked += 1
                checked_ids.append(driver.driver_id)

                if not driver.is_available():
                    continue

                d_sq = squared_distance(driver.x, driver.y, passenger.x, passenger.y)
                if d_sq < best_sq_distance:
                    best_sq_distance = d_sq
                    best_driver = driver

        if best_driver is not None:
            searched_min_x = (pc_col - ring) * cell_size
            searched_max_x = (pc_col + ring + 1) * cell_size
            searched_min_y = (pc_row - ring) * cell_size
            searched_max_y = (pc_row + ring + 1) * cell_size

            safe_radius = min(
                passenger.x - searched_min_x,
                searched_max_x - passenger.x,
                passenger.y - searched_min_y,
                searched_max_y - passenger.y,
            )

            if math.sqrt(best_sq_distance) <= safe_radius:
                final_safe_radius = safe_radius
                break

        ring += 1

    elapsed_ms = (time.perf_counter() - start_time) * 1000
    distance = math.sqrt(best_sq_distance) if best_driver is not None else None
    safe_radius_queue = DriverQueue()

    if final_safe_radius is not None:
        safe_radius_sq = final_safe_radius * final_safe_radius
        drivers_by_distance = []

        for (col, row) in checked_cells:
            bucket = grid.get_bucket(col, row)
            if bucket is None:
                continue

            for driver in bucket:
                if not driver.is_available():
                    continue

                d_sq = squared_distance(driver.x, driver.y, passenger.x, passenger.y)
                if d_sq <= safe_radius_sq:
                    drivers_by_distance.append((driver, math.sqrt(d_sq)))

        drivers_by_distance.sort(key=lambda item: item[1])
        for driver, driver_distance in drivers_by_distance:
            safe_radius_queue.enqueue(driver, driver_distance)

    return SearchResult(
        algorithm_name="Grid Search",
        nearest_driver=best_driver,
        distance=distance,
        drivers_checked=drivers_checked,
        execution_time_ms=elapsed_ms,
        big_o_complexity="O(k), k = drivers in nearby cells (amortized)",
        checked_driver_ids=checked_ids,
        checked_cells=checked_cells,
        safe_radius_driver_queue=safe_radius_queue.to_list(),
    )


if __name__ == "__main__":
    from simulation.generator import generate_random_drivers

    drivers = generate_random_drivers(2000)
    grid = SpatialGrid(drivers, cell_size=50)
    passenger = Passenger(x=500, y=350)

    result = grid_search_nearest(grid, passenger)
    print(result.summary())
    print(f"Cells visited: {len(result.checked_cells)}")
    print(f"(Total drivers on map: {len(drivers)} - notice how few were actually checked)")
