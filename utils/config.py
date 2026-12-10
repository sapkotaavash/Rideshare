
MAP_WIDTH = 1000        # width of the simulated city (drawable map area)
MAP_HEIGHT = 700         # height of the simulated city
SIDEBAR_WIDTH = 320      # width reserved for the control/stats panel
WINDOW_WIDTH = MAP_WIDTH + SIDEBAR_WIDTH
WINDOW_HEIGHT = MAP_HEIGHT

FPS = 60


DRIVER_COUNT_OPTIONS = [50, 100, 500, 1000, 5000]
DEFAULT_DRIVER_COUNT = 100

# Probability weights for a freshly generated driver's status.
# (Tuned so most drivers are available -> matching usually succeeds quickly,
#  but there's still a realistic mix of busy/offline drivers.)
STATUS_WEIGHTS = {
    "AVAILABLE": 0.7,
    "BUSY": 0.2,
    "OFFLINE": 0.1,
}

# How far (in pixels) a driver can randomly drift per movement tick.
DRIVER_MOVE_STEP = 2


GRID_CELL_SIZE = 50   # each cell is 50x50 pixels


COLOR_BACKGROUND = (24, 26, 32)
COLOR_MAP_BG = (32, 35, 44)
COLOR_SIDEBAR_BG = (20, 22, 28)
COLOR_GRID_LINE = (45, 48, 58)

COLOR_DRIVER_AVAILABLE = (46, 204, 113)   # green
COLOR_DRIVER_BUSY = (241, 196, 15)        # amber
COLOR_DRIVER_OFFLINE = (100, 100, 110)    # grey

COLOR_PASSENGER = (231, 76, 60)           # red
COLOR_MATCHED_DRIVER = (52, 152, 219)     # blue highlight
COLOR_CHECKED_DRIVER = (155, 89, 182)     # purple, "being examined" highlight
COLOR_SEARCHED_CELL = (52, 73, 94)        # highlight for grid-search cells

COLOR_TEXT = (230, 230, 235)
COLOR_TEXT_MUTED = (140, 143, 150)
COLOR_BUTTON = (44, 62, 80)
COLOR_BUTTON_HOVER = (60, 82, 105)
COLOR_BUTTON_ACTIVE = (52, 152, 219)

DRIVER_ICON_SIZE = 16     # bounding size for the motorcycle icon
PASSENGER_ICON_SIZE = 16  # bounding size for the person icon

SHOW_GRID_OVERLAY = True  # draw the cell grid lines on the map, for demo purposes
