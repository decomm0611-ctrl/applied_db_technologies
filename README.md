# Running Tracker

A local running tracker application with a SQLite database and a Streamlit web interface. Built as the final project for Applied Database Technologies at Indiana University.

## Project Structure

```
Module 10/
├── running_tracker.db              # SQLite database (main deliverable)
├── Running_Tracker_Database_Notebook.ipynb  # Jupyter notebook with schema creation and queries
├── streamlit_app.py                # Streamlit web application
├── requirements.txt                # Python dependencies
├── add_sample_data.py              # Script that populates extra sample runs
├── generate_report.py              # Script that generates the final report (.docx)
└── README.md                       # This file
```

## Database

The database (`running_tracker.db`) is the primary deliverable. It is a normalized SQLite database with the following tables:

| Table | Description |
|-------|-------------|
| users | Registered runners |
| surface_types | Road, Trail, Track, Treadmill, Gravel |
| run_types | Easy Run, Long Run, Tempo Run, Interval Run, Race, Recovery Run |
| routes | Named routes with surface type, zip code, and elevation gain |
| runs | Individual run records with distance, duration, pace, speed, effort |
| weather_conditions | Optional weather data linked to each run |

A `run_summary` view joins all tables for convenient querying.

### Key design decisions

- SQLite was chosen because the app runs locally with no need for a database server.
- Pace is stored in seconds per mile for easy sorting and comparison.
- Average speed is calculated from distance and duration, not entered manually.
- Weather is in a separate table because it may not be available for every run.
- Foreign keys use ON DELETE RESTRICT for lookup tables and ON DELETE CASCADE for weather (deleted with the parent run).
- Every connection must run `PRAGMA foreign_keys = ON` since SQLite does not enforce foreign keys by default.

### Sample data

The database ships with 67 runs across 3 users, 6 routes, and 6 run types covering March through May 2026.

## Streamlit Application

The web app provides a full interface to the database with the following pages:

- **Dashboard** - Summary metrics, weekly mileage by runner, run type distribution, effort distribution
- **Competition** - Leaderboard, category awards, head-to-head comparison with scorecard and charts
- **Running History** - Full run log with filters (runner, type, route, surface, date range, distance)
- **Progress Over Time** - Pace/speed trends, cumulative distance, rolling averages for a selected runner
- **By Workout Type** - Averages grouped by run type with bar charts
- **Temperature & Pace** - Pace by temperature range, scatter plots
- **Elevation & Pace** - Elevation vs pace/effort scatter plots
- **Tough Conditions** - Runs filtered by wind, rain, or high elevation
- **Quick Add Run** - Simplified form (sidebar button) for fast logging
- **Full Add Run** - Complete form with all weather fields
- **Manage Data** - Add users, add routes, delete runs

## How to Run

### Prerequisites

- Python 3.10 or later
- pip

### Install dependencies

```
pip install -r requirements.txt
```

### Launch the app

```
python -m streamlit run streamlit_app.py
```

The app will open at http://localhost:8501 in your browser.

### Run from the notebook

Open `Running_Tracker_Database_Notebook.ipynb` in VS Code or Jupyter to see the database creation code and all queries.

## Technologies

- Python 3.11
- SQLite 3
- Streamlit 1.48
- Pandas 2.2
- sqlite3 (standard library)

## Author

Andre Macarini Mascarenhas
Indiana University, 2026
