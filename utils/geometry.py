
import math


def euclidean_distance(x1: float, y1: float, x2: float, y2: float) -> float:
    """Standard straight-line distance between two points."""
    return math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)


def squared_distance(x1: float, y1: float, x2: float, y2: float) -> float:
   
    return (x1 - x2) ** 2 + (y1 - y2) ** 2


def clamp(value: float, low: float, high: float) -> float:
    
    return max(low, min(value, high))


def cell_coords_for_point(x: float, y: float, cell_size: int) -> tuple[int, int]:

    col = int(x // cell_size)
    row = int(y // cell_size)
    return col, row
