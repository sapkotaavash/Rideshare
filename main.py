from ui.app import App
from utils.config import DEFAULT_DRIVER_COUNT

if __name__ == "__main__":
    app = App(driver_count=DEFAULT_DRIVER_COUNT)
    app.run()
