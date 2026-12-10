

from collections import deque


class DriverQueue:
    """FIFO queue for ordered driver search results."""

    def __init__(self):
        self._items = deque()

    def enqueue(self, driver, distance: float) -> None:
        self._items.append((driver, distance))

    def dequeue(self):
        if self.is_empty():
            return None
        return self._items.popleft()

    def is_empty(self) -> bool:
        return len(self._items) == 0

    def to_list(self) -> list[tuple[object, float]]:
        return list(self._items)

    def __iter__(self):
        return iter(self._items)

    def __len__(self) -> int:
        return len(self._items)

    def __repr__(self) -> str:
        ids = [f"#{driver.driver_id}:{distance:.1f}px" for driver, distance in self._items]
        return f"DriverQueue([{', '.join(ids)}])"
