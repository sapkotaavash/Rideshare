import random
from models.driver import Driver, DriverStatus, _IdGenerator
from utils.config import MAP_WIDTH, MAP_HEIGHT, STATUS_WEIGHTS


def _random_status() -> DriverStatus:
    """Pick a status according to STATUS_WEIGHTS (see config.py)."""
    statuses = list(STATUS_WEIGHTS.keys())
    weights = list(STATUS_WEIGHTS.values())
    choice = random.choices(statuses, weights=weights, k=1)[0]
    return DriverStatus[choice]


def generate_random_drivers(count: int) -> list[Driver]:
  
    _IdGenerator.reset()  # so driver IDs restart cleanly each run
    drivers = []
    for _ in range(count):
        x = random.uniform(0, MAP_WIDTH)
        y = random.uniform(0, MAP_HEIGHT)
        status = _random_status()
        drivers.append(Driver(x=x, y=y, status=status))
    return drivers


if __name__ == "__main__":
    # Quick manual sanity check you can run directly:
    #     python -m simulation.generator
    sample = generate_random_drivers(10)
    for d in sample:
        print(d)
    available = sum(1 for d in sample if d.is_available())
    print(f"\n{available}/10 drivers available")
