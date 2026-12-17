# 🚕 Ride-Hailing DSA Simulator

An interactive ride-hailing simulation that demonstrates how data structures and algorithms can improve nearest-driver matching. The project compares a straightforward linear search with a spatial grid search and presents the work performed by each approach through a Pygame visualization.

## 🎓 Academic Information

This project is part of the curriculum project for the **Data Structures and Algorithms** subject at **Tribhuvan University, Institute of Engineering, Pulchowk Campus**.

| Detail | Information |
|:--|:--|
| 📚 Course | Data Structures and Algorithms |
| 🎓 Semester | Fourth Semester |
| 🏫 Institution | Pulchowk Campus, IOE, TU |
| 📅 Academic Year | 2026 |

## 👥 Team Members

- Aavash Sapkota
- Aayush Dulal
- Nirjal Paudel

## Project Overview

The simulator represents a city map containing drivers with different availability statuses. A user can click on the map to place a passenger. The application then runs and visualizes two driver-matching strategies:

1. **Linear Search** scans the driver list from beginning to end and selects the closest available driver.
2. **Spatial Grid Search** divides the map into cells, examines nearby cells in expanding rings, and stops once a mathematically safe radius proves that no farther cell can contain a closer driver.

For spatial grid search, available drivers inside the proven safe radius are placed into a FIFO queue after being ordered by their Euclidean distance from the passenger. The queue displays the nearest drivers first.

## Key Features

- Interactive Pygame-based city map.
- Randomly generated drivers with available, busy, and offline states.
- Click-to-place passenger location.
- Animated linear-search and spatial-grid-search demonstrations.
- Visual identification labels for every driver on the map.
- Nearest-driver matching based on Euclidean distance.
- Safe-radius queue showing the three closest eligible drivers.
- Comparison of the number of drivers checked by each search strategy.
- Display of search execution time and theoretical complexity.
- Reusable spatial index built once and queried for each passenger request.

## Data Structures and Algorithms

### Linear Search

Linear search checks every driver in the flat driver list. It provides a simple baseline for measuring the improvement achieved by spatial indexing.

- Time complexity: `O(n)`
- Space complexity: `O(n)` for the driver collection

### Spatial Grid Search

The map is partitioned into fixed-size grid cells. Drivers are stored in buckets based on their coordinates. During a search, the simulator starts at the passenger's cell and expands outward ring by ring. A safe-radius calculation determines when the search can stop without sacrificing correctness.

- Grid construction: `O(n)`
- Search: `O(k)` amortized, where `k` is the number of drivers in nearby cells
- Average lookup of a grid bucket: `O(1)` using a dictionary

### Driver Queue

The queue stores available drivers found within the safe radius in ascending order of distance. Its front represents the best immediate candidate for matching.

- Enqueue: `O(1)`
- Dequeue: `O(1)`
- Ordering candidates: `O(k log k)` for `k` eligible drivers in the safe radius

## Project Structure

```text
rideshare_dsa/
├── algorithms/
│   ├── grid_search.py       # Spatial grid nearest-driver search
│   ├── linear_search.py     # Baseline linear nearest-driver search
│   └── search_result.py     # Common search result model
├── assets/                  # Visual assets used by the interface
├── models/
│   ├── driver.py            # Driver model and availability status
│   └── passenger.py         # Passenger position model
├── simulation/
│   ├── generator.py         # Random driver generation
│   └── spatial_grid.py      # Spatial grid index
├── ui/
│   ├── app.py               # Pygame application and animation
│   └── icons.py             # Driver and passenger icons
├── utils/
│   ├── config.py            # Application configuration
│   ├── driver_queue.py      # FIFO driver queue
│   └── geometry.py          # Distance and coordinate utilities
├── main.py                  # Application entry point
└── requirements.txt         # Python dependencies
```

## Requirements

- Python 3.10 or newer
- Pygame 2.5.0 or newer

## Installation and Setup

Clone the repository and move into the project directory:

```bash
git clone https://github.com/sapkotaavash/Rideshare.git
cd rideshare_dsa
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

On Windows:

```bash
.venv\Scripts\activate
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

## Running the Simulator

```bash
python main.py
```

Click anywhere on the map to place a passenger and start the search comparison. The sidebar reports the matching result, search complexity, driver counts, and the safe-radius queue.

## Learning Objectives

This project demonstrates:

- The difference between brute-force search and spatial indexing.
- Practical use of dictionaries as spatial lookup structures.
- FIFO queue operations in a real matching workflow.
- Euclidean distance and squared-distance calculations.
- Algorithmic complexity analysis through a visual experiment.
- The importance of proving a search can safely terminate.

## Future Improvements

- Add dynamic driver movement and real-time grid updates.
- Support multiple simultaneous passenger requests.
- Add route distance or road-network-aware matching.
- Persist simulation statistics for repeated experiments.
- Add automated tests and benchmark reports.

## License

This project was developed for academic and educational purposes as part of the DSA curriculum project at TU, Pulchowk Campus.
