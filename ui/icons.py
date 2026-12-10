"""
ui/icons.py
-----------
Draws icons for drivers and passengers.

Driver icon (motorcycle): loaded from assets/motorcycle.png and recolored
    per status/highlight state at runtime. See _MotorcycleIcon below for
    how the recoloring works and why it's cached.

Passenger icon (person): still drawn procedurally from basic shapes - see
    draw_person_icon(). Not every icon needs to be an image file; a
    silhouette this simple is just as easy to draw directly.
"""

import os
import pygame

# Resolve the path to assets/motorcycle.png relative to THIS file's
# location, not to whatever folder the program happens to be launched
# from. Without this, "assets/motorcycle.png" would only work if you
# ran main.py from inside rideshare_dsa/ specifically - os.path.dirname
# twice walks up from ui/icons.py to the project root, then into assets/.
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_MOTORCYCLE_PNG_PATH = os.path.join(_PROJECT_ROOT, "assets", "motorcycle.png")


class _MotorcycleIcon:
    """
    Loads assets/motorcycle.png once, then produces recolored, correctly
    -sized copies on demand - caching every (color, size) combination it's
    ever asked for, so the expensive work (scaling + recoloring) only
    happens once per unique combination, not once per driver per frame.

    Why caching matters here specifically:
        With up to 5,000 drivers on screen, and only ~5 possible colors
        (available/busy/offline/checked/matched) and 2 sizes (normal,
        matched-highlight), there are only ~10 actual variants that will
        ever be needed. Without caching, we'd redo this work 5,000 times
        a frame instead of ~10 times total across the whole run.
    """

    def __init__(self, path: str):
        self._base_image = pygame.image.load(path).convert_alpha()
        self._cache: dict[tuple[tuple, int], pygame.Surface] = {}

    def get(self, color: tuple, size: int) -> pygame.Surface:
        key = (color, size)
        cached = self._cache.get(key)
        if cached is not None:
            return cached

        built = self._build(color, size)
        self._cache[key] = built
        return built

    def _build(self, color: tuple, size: int) -> pygame.Surface:
        # Scale to the requested size, preserving the icon's aspect ratio.
        base_w, base_h = self._base_image.get_size()
        aspect = base_h / base_w
        target_size = (size, int(size * aspect))
        scaled = pygame.transform.smoothscale(self._base_image, target_size)

        # Recolor: build a mask from the icon's alpha channel (opaque
        # stroke vs transparent background), then paint that mask in the
        # requested solid color. This is what lets the SAME png become
        # green, amber, gray, purple, or blue depending on driver status -
        # we're not limited to whatever color the original artwork was.
        mask = pygame.mask.from_surface(scaled)
        recolored = mask.to_surface(setcolor=(*color, 255), unsetcolor=(0, 0, 0, 0))
        return recolored.convert_alpha()


# Module-level singleton - loaded lazily on first use, not at import time,
# so simply importing this file doesn't require pygame's display to
# already be initialized.
_motorcycle_icon: _MotorcycleIcon | None = None


def _get_motorcycle_icon() -> _MotorcycleIcon:
    global _motorcycle_icon
    if _motorcycle_icon is None:
        _motorcycle_icon = _MotorcycleIcon(_MOTORCYCLE_PNG_PATH)
    return _motorcycle_icon


def draw_motorcycle_icon(surface: pygame.Surface, center: tuple[int, int], color: tuple, size: int = 16):
    """
    Draws the motorcycle icon, recolored to `color`, centered at `center`.
    Same signature as before this file switched from hand-drawn shapes to
    a loaded image - callers in app.py did not need to change at all.
    """
    icon = _get_motorcycle_icon().get(color, size)
    rect = icon.get_rect(center=center)
    surface.blit(icon, rect)


def draw_person_icon(surface: pygame.Surface, center: tuple[int, int], color: tuple, size: int = 16):
    """
    A classic "person" pictogram: circle head + trapezoid body -
    the same silhouette style used on restroom signs and map pins,
    chosen specifically because it stays legible at very small sizes.
    """
    cx, cy = center
    s = size / 16.0

    head_radius = max(2, int(3 * s))
    head_center = (int(cx), int(cy - 5 * s))
    pygame.draw.circle(surface, color, head_center, head_radius)

    body_points = [
        (int(cx - 5 * s), int(cy + 6 * s)),
        (int(cx + 5 * s), int(cy + 6 * s)),
        (int(cx + 3 * s), int(cy - 1 * s)),
        (int(cx - 3 * s), int(cy - 1 * s)),
    ]
    pygame.draw.polygon(surface, color, body_points)
