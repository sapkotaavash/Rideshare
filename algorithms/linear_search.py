

import math
import time

from models.driver import Driver
from models.passenger import Passenger
from utils.geometry import squared_distance
from algorithms.search_result import SearchResult


def linear_search_nearest(drivers: list[Driver], passenger: Passenger) -> SearchResult:
   
    start_time = time.perf_counter()

    best_driver: Driver | None = None
    best_sq_distance: float = float("inf")
    checked_ids: list[int] = []
    drivers_checked = 0

    for driver in drivers:
        drivers_checked += 1
        checked_ids.append(driver.driver_id)

        if not driver.is_available():
            continue  # still "checked" (we had to read its status), just not matchable

        d_sq = squared_distance(driver.x, driver.y, passenger.x, passenger.y)
        if d_sq < best_sq_distance:
            best_sq_distance = d_sq
            best_driver = driver

    elapsed_ms = (time.perf_counter() - start_time) * 1000

    distance = math.sqrt(best_sq_distance) if best_driver is not None else None

    return SearchResult(
        algorithm_name="Linear Search",
        nearest_driver=best_driver,
        distance=distance,
        drivers_checked=drivers_checked,
        execution_time_ms=elapsed_ms,
        big_o_complexity="O(n)",
        checked_driver_ids=checked_ids,
        checked_cells=[],  # linear search has no concept of cells
    )


if __name__ == "__main__":
    # Manual smoke test: python -m algorithms.linear_search
    from simulation.generator import generate_random_drivers

    drivers = generate_random_drivers(1000)
    passenger = Passenger(x=500, y=350)

    result = linear_search_nearest(drivers, passenger)
    print(result.summary())
    print(f"Total drivers in list: {len(drivers)}")
    print(f"Drivers checked: {result.drivers_checked} (should equal total)")
