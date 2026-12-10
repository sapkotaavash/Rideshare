"""
ui/app.py
---------
The GUI. As of this version, a click triggers a scripted sequence, not
just one search:

    1. "linear"       - animate the Linear Search sweep across all drivers
    2. "linear_pause" - hold on Linear's result for a moment, so it can
                         actually be read before moving on
    3. "grid"          - animate the Grid Search ripple, cell by cell,
                         then show the safe-radius queue in ascending
                         distance order
    4. "done"          - both results stay on screen together with a
                         side-by-side comparison panel and bar chart

Why run BOTH algorithms on every click, back to back, instead of one at
a time?
    Linear Search's whole purpose in this project is to be the honest
    baseline that makes Grid Search's speed provable rather than just
    asserted - like a control group in an experiment. Showing them
    sequentially, then comparing, is what actually demonstrates that.
"""

import sys
import pygame

from models.passenger import Passenger
from simulation.generator import generate_random_drivers
from simulation.spatial_grid import SpatialGrid
from algorithms.linear_search import linear_search_nearest
from algorithms.grid_search import grid_search_nearest
from ui import icons
from utils import config as cfg

LINEAR_PAUSE_SECONDS = 0.8
SWEEP_TARGET_SECONDS = 1.5


class App:
    def __init__(self, driver_count: int = cfg.DEFAULT_DRIVER_COUNT):
        pygame.init()
        pygame.display.set_caption("Ride-Hailing DSA Simulator")

        self.screen = pygame.display.set_mode((cfg.WINDOW_WIDTH, cfg.WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("consolas", 18)
        self.font_small = pygame.font.SysFont("consolas", 14)

        # --- Simulation state ---
        self.drivers = generate_random_drivers(driver_count)
        self.passenger: Passenger | None = None
        self.running = True

        self.driver_by_id = {d.driver_id: d for d in self.drivers}

        # The spatial index (Phase 5) is built once, up front, and reused
        # by every Grid Search from now on - exactly the "build once,
        # query many times" idea explained back when spatial_grid.py
        # was written.
        self.spatial_grid = SpatialGrid(self.drivers, cell_size=cfg.GRID_CELL_SIZE)

        # A small translucent surface, reused every time we need to paint
        # a highlighted grid cell, rather than rebuilding it every frame.
        self._cell_highlight_surface = pygame.Surface(
            (cfg.GRID_CELL_SIZE, cfg.GRID_CELL_SIZE), pygame.SRCALPHA
        )
        self._cell_highlight_surface.fill((*cfg.COLOR_SEARCHED_CELL, 100))

        # --- Search / animation state ---
        self.linear_result = None
        self.grid_result = None
        self.search_phase: str | None = None  # None | "linear" | "linear_pause" | "grid" | "done"
        self.phase_index = 0
        self.phase_step = 1
        self.pause_frames_remaining = 0

    # ------------------------------------------------------------------
    # Main loop
    # ------------------------------------------------------------------
    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(cfg.FPS)

        pygame.quit()
        sys.exit()

    # ------------------------------------------------------------------
    # Input handling
    # ------------------------------------------------------------------
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                self._handle_click(event.pos)

    def _handle_click(self, pos: tuple[int, int]):
        x, y = pos
        if x < cfg.MAP_WIDTH and y < cfg.MAP_HEIGHT:
            self.passenger = Passenger(x=x, y=y)
            self._start_comparison()

    # ------------------------------------------------------------------
    # Search + the 4-phase animation sequence
    # ------------------------------------------------------------------
    def _start_comparison(self):
        """Run BOTH algorithms instantly (so timing stays accurate),
        then kick off the scripted playback: Linear sweep first."""
        self.linear_result = linear_search_nearest(self.drivers, self.passenger)
        self.grid_result = grid_search_nearest(self.spatial_grid, self.passenger)
        self._begin_phase("linear")

    def _begin_phase(self, phase: str):
        """Set up a fresh sweep for `phase`, sizing the per-frame step so
        the whole sweep takes about SWEEP_TARGET_SECONDS regardless of
        how many items there are to reveal."""
        self.search_phase = phase
        self.phase_index = 0

        if phase == "linear":
            total = len(self.linear_result.checked_driver_ids)
        elif phase == "grid":
            total = len(self.grid_result.checked_cells)
        else:
            total = 0

        target_frames = int(cfg.FPS * SWEEP_TARGET_SECONDS)
        self.phase_step = max(1, total // target_frames) if total else 1

    def update(self):
        if self.search_phase == "linear":
            self._advance_sweep(
                total=len(self.linear_result.checked_driver_ids),
                on_finish=lambda: self._begin_pause(),
            )

        elif self.search_phase == "linear_pause":
            self.pause_frames_remaining -= 1
            if self.pause_frames_remaining <= 0:
                self._begin_phase("grid")

        elif self.search_phase == "grid":
            self._advance_sweep(
                total=len(self.grid_result.checked_cells),
                on_finish=lambda: setattr(self, "search_phase", "done"),
            )

    def _advance_sweep(self, total: int, on_finish):
        self.phase_index += self.phase_step
        if self.phase_index >= total:
            self.phase_index = total
            on_finish()

    def _begin_pause(self):
        self.search_phase = "linear_pause"
        self.pause_frames_remaining = int(cfg.FPS * LINEAR_PAUSE_SECONDS)

    def _grid_checked_driver_ids_so_far(self) -> set:
        """Every driver ID that belongs to any cell revealed so far during
        the grid sweep. This is what lets us purple-highlight drivers
        during the grid animation the same way we do for linear."""
        ids = set()
        for (col, row) in self.grid_result.checked_cells[: self.phase_index]:
            bucket = self.spatial_grid.get_bucket(col, row)
            if bucket:
                for driver in bucket:
                    ids.add(driver.driver_id)
        return ids

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------
    def render(self):
        self._draw_map_background()
        self._draw_grid_overlay()
        self._draw_search_cells_overlay()
        self._draw_sidebar()
        self._draw_drivers()
        self._draw_passenger()
        pygame.display.flip()

    def _draw_map_background(self):
        map_rect = pygame.Rect(0, 0, cfg.MAP_WIDTH, cfg.MAP_HEIGHT)
        pygame.draw.rect(self.screen, cfg.COLOR_MAP_BG, map_rect)

    def _draw_grid_overlay(self):
        if not cfg.SHOW_GRID_OVERLAY:
            return
        for x in range(0, cfg.MAP_WIDTH, cfg.GRID_CELL_SIZE):
            pygame.draw.line(self.screen, cfg.COLOR_GRID_LINE, (x, 0), (x, cfg.MAP_HEIGHT), width=1)
        for y in range(0, cfg.MAP_HEIGHT, cfg.GRID_CELL_SIZE):
            pygame.draw.line(self.screen, cfg.COLOR_GRID_LINE, (0, y), (cfg.MAP_WIDTH, y), width=1)

    def _draw_search_cells_overlay(self):
        """Paint a translucent highlight over every grid cell the search
        has touched. During 'grid', only the cells revealed so far;
        during 'done', the full set, so the final searched region stays
        visible for reference."""
        if self.search_phase == "grid":
            cells = self.grid_result.checked_cells[: self.phase_index]
        elif self.search_phase == "done":
            cells = self.grid_result.checked_cells
        else:
            return

        for (col, row) in cells:
            x, y = col * cfg.GRID_CELL_SIZE, row * cfg.GRID_CELL_SIZE
            if 0 <= x < cfg.MAP_WIDTH and 0 <= y < cfg.MAP_HEIGHT:
                self.screen.blit(self._cell_highlight_surface, (x, y))

    def _driver_color(self, driver) -> tuple:
        from models.driver import DriverStatus
        return {
            DriverStatus.AVAILABLE: cfg.COLOR_DRIVER_AVAILABLE,
            DriverStatus.BUSY: cfg.COLOR_DRIVER_BUSY,
            DriverStatus.OFFLINE: cfg.COLOR_DRIVER_OFFLINE,
        }[driver.status]

    def _draw_drivers(self):
        checked_ids: set = set()
        matched_id = None

        if self.search_phase == "linear":
            checked_ids = set(self.linear_result.checked_driver_ids[: self.phase_index])
        elif self.search_phase == "linear_pause":
            if self.linear_result.nearest_driver:
                matched_id = self.linear_result.nearest_driver.driver_id
        elif self.search_phase == "grid":
            checked_ids = self._grid_checked_driver_ids_so_far()
        elif self.search_phase == "done":
            if self.grid_result.nearest_driver:
                matched_id = self.grid_result.nearest_driver.driver_id

        for driver in self.drivers:
            if driver.driver_id == matched_id:
                color = cfg.COLOR_MATCHED_DRIVER
                size = cfg.DRIVER_ICON_SIZE + 4
            elif driver.driver_id in checked_ids:
                color = cfg.COLOR_CHECKED_DRIVER
                size = cfg.DRIVER_ICON_SIZE
            else:
                color = self._driver_color(driver)
                size = cfg.DRIVER_ICON_SIZE
            icons.draw_motorcycle_icon(self.screen, (int(driver.x), int(driver.y)), color, size=size)
            self._draw_driver_label(driver)

        if matched_id is not None:
            d = self.driver_by_id[matched_id]
            pygame.draw.circle(
                self.screen, cfg.COLOR_MATCHED_DRIVER, (int(d.x), int(d.y)), cfg.DRIVER_ICON_SIZE, width=2
            )

    def _draw_passenger(self):
        if self.passenger is None:
            return
        pos = (int(self.passenger.x), int(self.passenger.y))
        icons.draw_person_icon(self.screen, pos, cfg.COLOR_PASSENGER, size=cfg.PASSENGER_ICON_SIZE)

    def _draw_driver_label(self, driver):
        label = self.font_small.render(f"#{driver.driver_id}", True, cfg.COLOR_TEXT)
        label_rect = label.get_rect(center=(int(driver.x), int(driver.y) - cfg.DRIVER_ICON_SIZE - 8))
        label_bg = label_rect.inflate(4, 2)

        if label_bg.left < 0:
            label_bg.left = 0
        if label_bg.right > cfg.MAP_WIDTH:
            label_bg.right = cfg.MAP_WIDTH
        if label_bg.top < 0:
            label_bg.top = 0

        label_rect.center = label_bg.center
        pygame.draw.rect(self.screen, cfg.COLOR_MAP_BG, label_bg, border_radius=2)
        self.screen.blit(label, label_rect)

    # ------------------------------------------------------------------
    # Sidebar
    # ------------------------------------------------------------------
    def _draw_sidebar(self):
        sidebar_rect = pygame.Rect(cfg.MAP_WIDTH, 0, cfg.SIDEBAR_WIDTH, cfg.WINDOW_HEIGHT)
        pygame.draw.rect(self.screen, cfg.COLOR_SIDEBAR_BG, sidebar_rect)

        pad = 20
        x = cfg.MAP_WIDTH + pad
        y = pad

        self._draw_text("Ride-Hailing DSA Sim", x, y, self.font, cfg.COLOR_TEXT)
        y += 40

        self._draw_text(f"Drivers on map: {len(self.drivers)}", x, y, self.font_small, cfg.COLOR_TEXT_MUTED)
        y += 24

        available = sum(1 for d in self.drivers if d.is_available())
        self._draw_text(f"Available: {available}", x, y, self.font_small, cfg.COLOR_DRIVER_AVAILABLE)
        y += 24

        if self.passenger:
            self._draw_text(
                f"Passenger at ({int(self.passenger.x)}, {int(self.passenger.y)})",
                x, y, self.font_small, cfg.COLOR_PASSENGER
            )
            y += 24
        else:
            self._draw_text("Click the map to place a passenger", x, y, self.font_small, cfg.COLOR_TEXT_MUTED)
            y += 24

        if self.search_phase is None:
            return

        # --- Linear Search block ---
        y += 16
        self._draw_text("--- Linear Search ---", x, y, self.font_small, cfg.COLOR_TEXT)
        y += 22
        if self.search_phase == "linear":
            self._draw_text("Searching...", x, y, self.font_small, cfg.COLOR_CHECKED_DRIVER)
            y += 22
        else:
            y = self._draw_result_stats(self.linear_result, x, y)

        # --- Grid Search block (only once Linear has actually finished) ---
        if self.search_phase in ("grid", "done"):
            y += 16
            self._draw_text("--- Grid Search ---", x, y, self.font_small, cfg.COLOR_TEXT)
            y += 22
            if self.search_phase == "grid":
                self._draw_text("Searching...", x, y, self.font_small, cfg.COLOR_CHECKED_DRIVER)
                y += 22
            else:
                y = self._draw_result_stats(self.grid_result, x, y)

        # --- Comparison, once both are done ---
        if self.search_phase == "done":
            y = self._draw_comparison(x, y)

        if self.search_phase in ("grid", "done"):
            self._draw_queue_inspector(x, y + 14)

    def _draw_result_stats(self, result, x: int, y: int) -> int:
        """Shared by both the Linear and Grid blocks so the two stay
        visually consistent - same fields, same order, easy to compare
        at a glance."""
        if result.nearest_driver:
            self._draw_text(f"Matched: Driver #{result.nearest_driver.driver_id}", x, y, self.font_small, cfg.COLOR_MATCHED_DRIVER)
            y += 22
            self._draw_text(f"Distance: {result.distance:.1f}px", x, y, self.font_small, cfg.COLOR_TEXT_MUTED)
            y += 22
        else:
            self._draw_text("No available driver found", x, y, self.font_small, cfg.COLOR_PASSENGER)
            y += 22

        self._draw_text(f"Time: {result.execution_time_ms:.3f} ms", x, y, self.font_small, cfg.COLOR_TEXT_MUTED)
        y += 22
        self._draw_text(f"Complexity: {result.big_o_complexity}", x, y, self.font_small, cfg.COLOR_TEXT_MUTED)
        y += 22
        return y

    def _draw_comparison(self, x: int, y: int) -> int:
        y += 16
        self._draw_text("--- Comparison ---", x, y, self.font_small, cfg.COLOR_TEXT)
        y += 24

        lin_checked = self.linear_result.drivers_checked
        grid_checked = self.grid_result.drivers_checked

        bar_max_w = cfg.SIDEBAR_WIDTH - 2 * 20
        scale = bar_max_w / max(lin_checked, grid_checked, 1)
        bar_h = 16

        self._draw_text(f"Linear: {lin_checked} checked", x, y, self.font_small, cfg.COLOR_CHECKED_DRIVER)
        y += 18
        lin_w = max(2, int(lin_checked * scale))
        pygame.draw.rect(self.screen, cfg.COLOR_CHECKED_DRIVER, (x, y, lin_w, bar_h), border_radius=3)
        y += bar_h + 12

        self._draw_text(f"Grid: {grid_checked} checked", x, y, self.font_small, cfg.COLOR_MATCHED_DRIVER)
        y += 18
        grid_w = max(2, int(grid_checked * scale))
        pygame.draw.rect(self.screen, cfg.COLOR_MATCHED_DRIVER, (x, y, grid_w, bar_h), border_radius=3)
        y += bar_h + 14

        if grid_checked > 0:
            speedup = lin_checked / grid_checked
            self._draw_text(f"Grid checked ~{speedup:.1f}x fewer drivers", x, y, self.font_small, cfg.COLOR_DRIVER_AVAILABLE)
            y += 22
        return y

    # ------------------------------------------------------------------
    # Safe-radius queue inspector
    # ------------------------------------------------------------------
    def _draw_queue_inspector(self, x: int, y: int):
        """Shows available drivers inside the grid search safe radius,
        ordered by distance from the passenger."""
        if self.search_phase not in ("grid", "done"):
            return
        if self.search_phase == "grid" and self.phase_index < len(self.grid_result.checked_cells):
            return

        queue_items = self.grid_result.safe_radius_driver_queue

        self._draw_text("--- Safe Radius Queue ---", x, y, self.font_small, cfg.COLOR_TEXT)
        y += 22
        self._draw_text("(front = nearest driver)", x, y, self.font_small, cfg.COLOR_TEXT_MUTED)
        y += 26

        if not queue_items:
            self._draw_text("empty - no available drivers inside safe radius", x, y, self.font_small, cfg.COLOR_TEXT_MUTED)
            return

        row_h = 24
        max_shown = 3
        shown = queue_items[:max_shown]

        for rank, (driver, distance) in enumerate(shown, start=1):
            self._draw_text(
                f"{rank}. Driver #{driver.driver_id} - {distance:.0f}px",
                x,
                y,
                self.font_small,
                cfg.COLOR_TEXT,
            )
            y += row_h

    def _draw_text(self, text, x, y, font, color):
        surface = font.render(text, True, color)
        self.screen.blit(surface, (x, y))


if __name__ == "__main__":
    App().run()
