"""Add more sample data to the running_tracker.db for richer visualizations."""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "running_tracker.db")
conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON;")


def calculate_run_metrics(distance_miles, duration_minutes):
    pace_seconds = round((duration_minutes * 60) / distance_miles)
    pace_minutes = pace_seconds // 60
    remaining_seconds = pace_seconds % 60
    pace_text = f"{pace_minutes}:{remaining_seconds:02d}"
    speed_mph = round(distance_miles / (duration_minutes / 60), 2)
    return pace_text, pace_seconds, speed_mph


def add_run(user_id, route_id, run_type_id, run_date, start_time,
            distance_miles, duration_minutes, perceived_effort, comments,
            temperature_f, feels_like_f, humidity_percent, wind_speed_mph,
            wind_direction, precipitation_inches, weather_description, air_quality_index):
    pace_text, pace_seconds, speed_mph = calculate_run_metrics(distance_miles, duration_minutes)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO runs (user_id, route_id, run_type_id, run_date, start_time,
            distance_miles, duration_minutes, average_pace, average_pace_seconds,
            average_speed_mph, perceived_effort, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, (user_id, route_id, run_type_id, run_date, start_time,
          distance_miles, duration_minutes, pace_text, pace_seconds,
          speed_mph, perceived_effort, comments))
    run_id = cursor.lastrowid
    cursor.execute("""
        INSERT INTO weather_conditions (run_id, temperature_f, feels_like_f, humidity_percent,
            wind_speed_mph, wind_direction, precipitation_inches, weather_description, air_quality_index)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, (run_id, temperature_f, feels_like_f, humidity_percent, wind_speed_mph,
          wind_direction, precipitation_inches, weather_description, air_quality_index))
    return run_id


# Additional runs for Andre Mascarenhas (user_id=1)
new_runs = [
    # March continued
    (1, 2, 1, "2026-03-20", "07:00", 3.50, 30.80, 5, "Easy morning shakeout.", 52.0, 50.0, 55.0, 4.0, "E", 0.00, "Clear", 38),
    (1, 1, 3, "2026-03-23", "18:00", 4.50, 36.00, 7, "Pushed the tempo hard today.", 58.0, 56.0, 50.0, 8.0, "SW", 0.00, "Partly cloudy", 44),
    (1, 3, 2, "2026-03-27", "08:30", 8.00, 78.00, 8, "Long trail run, legs felt heavy.", 54.0, 52.0, 65.0, 6.0, "N", 0.01, "Overcast", 36),
    (1, 4, 4, "2026-03-30", "17:00", 5.50, 42.00, 9, "800m repeats, very tough.", 61.0, 60.0, 48.0, 3.0, "S", 0.00, "Clear", 50),
    # April
    (1, 1, 1, "2026-04-02", "06:45", 3.20, 27.50, 4, "Perfect easy run.", 55.0, 53.0, 60.0, 7.0, "NW", 0.00, "Sunny", 35),
    (1, 2, 3, "2026-04-05", "17:45", 5.00, 39.50, 7, "Tempo felt smoother this week.", 62.0, 61.0, 52.0, 5.0, "W", 0.00, "Clear", 42),
    (1, 6, 1, "2026-04-08", "07:30", 4.00, 36.00, 5, "Gravel path easy run.", 48.0, 45.0, 70.0, 10.0, "N", 0.00, "Cloudy", 40),
    (1, 3, 2, "2026-04-12", "08:00", 9.00, 85.50, 8, "Longest run yet. Beautiful trail.", 58.0, 56.0, 62.0, 4.0, "E", 0.00, "Partly cloudy", 33),
    (1, 4, 4, "2026-04-15", "17:30", 6.00, 45.00, 9, "Mile repeats on the track.", 65.0, 65.0, 44.0, 2.0, "None", 0.00, "Clear", 48),
    (1, 1, 5, "2026-04-19", "08:00", 6.20, 47.50, 9, "10K race - new PR!", 52.0, 50.0, 58.0, 8.0, "NE", 0.00, "Cool and clear", 37),
    (1, 5, 6, "2026-04-21", "20:00", 2.00, 20.00, 2, "Easy recovery after race.", 70.0, 70.0, 38.0, 0.0, "None", 0.00, "Indoor", 18),
    (1, 2, 1, "2026-04-24", "07:00", 4.00, 34.00, 5, "Back to easy running.", 64.0, 63.0, 55.0, 6.0, "S", 0.00, "Warm and sunny", 45),
    (1, 1, 3, "2026-04-27", "18:15", 4.80, 37.00, 7, "Tempo progression run.", 68.0, 67.0, 50.0, 4.0, "SW", 0.00, "Clear", 52),
    (1, 3, 2, "2026-04-30", "07:45", 10.00, 98.00, 9, "Double digit long run!", 55.0, 53.0, 68.0, 5.0, "W", 0.00, "Overcast", 34),
    # May
    (1, 1, 1, "2026-05-03", "06:30", 3.50, 29.00, 4, "Effortless morning miles.", 60.0, 58.0, 55.0, 3.0, "NE", 0.00, "Clear", 38),
    (1, 4, 4, "2026-05-06", "17:30", 5.00, 37.50, 8, "Track intervals felt great.", 72.0, 74.0, 42.0, 2.0, "S", 0.00, "Hot and sunny", 55),
    (1, 2, 3, "2026-05-09", "18:00", 5.50, 42.00, 7, "Tempo in the heat - tough.", 78.0, 82.0, 60.0, 5.0, "SW", 0.00, "Humid", 58),
    (1, 6, 1, "2026-05-12", "07:00", 4.50, 40.50, 5, "Gravel path in the morning dew.", 62.0, 60.0, 75.0, 3.0, "E", 0.00, "Foggy", 32),
    (1, 3, 2, "2026-05-16", "07:30", 11.00, 106.00, 9, "New longest run. Felt strong.", 65.0, 63.0, 58.0, 6.0, "N", 0.00, "Partly cloudy", 36),
    (1, 1, 5, "2026-05-20", "07:45", 3.10, 23.00, 10, "5K race - all out!", 68.0, 67.0, 50.0, 4.0, "W", 0.00, "Perfect racing weather", 40),

    # Jordan Lee (user_id=2) - more runs
    (2, 1, 1, "2026-03-14", "07:00", 3.00, 27.00, 4, "Easy canal loop.", 42.0, 39.0, 65.0, 8.0, "N", 0.00, "Cool", 38),
    (2, 2, 3, "2026-03-18", "18:00", 4.00, 33.50, 7, "Tempo on the Monon.", 50.0, 48.0, 60.0, 6.0, "W", 0.00, "Clear", 43),
    (2, 4, 4, "2026-03-22", "16:00", 4.50, 36.00, 8, "Track workout - 400m reps.", 55.0, 53.0, 50.0, 4.0, "S", 0.00, "Sunny", 46),
    (2, 6, 2, "2026-03-26", "09:00", 7.00, 65.00, 7, "Long gravel run.", 48.0, 45.0, 68.0, 9.0, "E", 0.00, "Overcast", 39),
    (2, 1, 1, "2026-03-30", "07:15", 3.50, 30.00, 5, "Routine easy run.", 52.0, 50.0, 55.0, 5.0, "NE", 0.00, "Clear", 41),
    (2, 2, 1, "2026-04-03", "07:00", 4.00, 34.50, 5, "Easy Monon miles.", 58.0, 56.0, 52.0, 6.0, "SW", 0.00, "Warm", 44),
    (2, 4, 4, "2026-04-07", "17:00", 5.00, 40.00, 8, "Mile repeats.", 62.0, 61.0, 48.0, 3.0, "None", 0.00, "Clear", 50),
    (2, 6, 2, "2026-04-11", "08:30", 8.50, 78.00, 8, "Long gravel run - PR distance.", 54.0, 52.0, 63.0, 7.0, "N", 0.00, "Cloudy", 37),
    (2, 1, 3, "2026-04-15", "18:00", 4.50, 35.50, 7, "Tempo progression.", 66.0, 65.0, 50.0, 5.0, "W", 0.00, "Clear", 47),
    (2, 2, 5, "2026-04-20", "08:00", 6.20, 49.00, 9, "10K race effort.", 55.0, 53.0, 55.0, 8.0, "NE", 0.00, "Great race day", 38),
    (2, 5, 6, "2026-04-22", "19:30", 2.00, 20.50, 2, "Recovery run on treadmill.", 70.0, 70.0, 40.0, 0.0, "None", 0.00, "Indoor", 20),
    (2, 1, 1, "2026-04-26", "07:00", 4.00, 33.00, 5, "Back to easy running.", 62.0, 60.0, 58.0, 4.0, "S", 0.00, "Sunny", 43),
    (2, 4, 4, "2026-04-30", "17:00", 5.50, 42.50, 8, "800m repeats - getting faster.", 68.0, 67.0, 45.0, 3.0, "SW", 0.00, "Clear", 51),
    (2, 6, 2, "2026-05-04", "08:00", 9.00, 82.00, 8, "New long run record!", 60.0, 58.0, 62.0, 5.0, "E", 0.00, "Partly cloudy", 36),
    (2, 1, 3, "2026-05-08", "18:00", 5.00, 38.50, 7, "Strong tempo effort.", 72.0, 74.0, 55.0, 4.0, "S", 0.00, "Hot", 54),
    (2, 2, 1, "2026-05-12", "07:00", 4.50, 38.00, 5, "Easy Monon run.", 65.0, 63.0, 58.0, 6.0, "NW", 0.00, "Clear", 42),
    (2, 1, 5, "2026-05-17", "08:00", 3.10, 22.50, 10, "5K race - massive PR!", 64.0, 62.0, 50.0, 5.0, "W", 0.00, "Perfect", 39),

    # Taylor Smith (user_id=3) - more runs
    (3, 1, 1, "2026-03-10", "07:30", 3.00, 26.50, 4, "Easy canal run.", 47.0, 44.0, 62.0, 7.0, "N", 0.00, "Cloudy", 40),
    (3, 4, 4, "2026-03-13", "16:30", 4.00, 32.00, 8, "Track 200m reps.", 53.0, 51.0, 50.0, 5.0, "W", 0.00, "Clear", 48),
    (3, 2, 2, "2026-03-17", "09:00", 6.00, 55.00, 7, "Long run on Monon.", 50.0, 47.0, 60.0, 9.0, "NE", 0.00, "Breezy", 42),
    (3, 1, 3, "2026-03-20", "18:00", 4.00, 31.00, 7, "Fast tempo.", 56.0, 54.0, 52.0, 4.0, "S", 0.00, "Clear", 45),
    (3, 5, 6, "2026-03-22", "19:30", 2.50, 24.00, 3, "Treadmill recovery.", 68.0, 68.0, 38.0, 0.0, "None", 0.00, "Indoor", 20),
    (3, 4, 4, "2026-03-26", "16:30", 5.00, 39.00, 8, "Track mile repeats.", 58.0, 56.0, 48.0, 3.0, "None", 0.00, "Clear", 47),
    (3, 2, 2, "2026-03-30", "08:30", 7.50, 67.00, 8, "Longer run - building distance.", 52.0, 50.0, 63.0, 6.0, "E", 0.00, "Overcast", 38),
    (3, 1, 1, "2026-04-02", "07:00", 3.50, 29.50, 4, "Easy morning miles.", 55.0, 53.0, 57.0, 5.0, "NW", 0.00, "Clear", 36),
    (3, 4, 4, "2026-04-06", "16:30", 5.50, 41.50, 9, "Intense track session.", 62.0, 61.0, 45.0, 2.0, "S", 0.00, "Sunny", 50),
    (3, 3, 2, "2026-04-10", "08:00", 8.00, 72.00, 8, "Trail long run - elevation PR.", 50.0, 48.0, 65.0, 7.0, "N", 0.00, "Cool", 35),
    (3, 1, 3, "2026-04-13", "18:00", 5.00, 38.00, 7, "Tempo on the canal.", 64.0, 63.0, 50.0, 4.0, "W", 0.00, "Clear", 44),
    (3, 1, 5, "2026-04-18", "08:00", 3.10, 22.00, 10, "5K race - crushed it!", 55.0, 53.0, 52.0, 6.0, "NE", 0.00, "Perfect race day", 37),
    (3, 5, 6, "2026-04-20", "20:00", 2.00, 19.50, 2, "Easy recovery.", 70.0, 70.0, 40.0, 0.0, "None", 0.00, "Indoor", 18),
    (3, 2, 1, "2026-04-24", "07:00", 4.50, 37.00, 5, "Relaxed Monon run.", 66.0, 64.0, 55.0, 5.0, "SW", 0.00, "Warm", 46),
    (3, 4, 4, "2026-04-28", "17:00", 6.00, 44.00, 9, "Track workout - 1200m reps.", 70.0, 70.0, 44.0, 2.0, "None", 0.00, "Hot", 53),
    (3, 3, 2, "2026-05-02", "08:00", 10.00, 92.00, 9, "First double-digit run!", 58.0, 56.0, 60.0, 5.0, "E", 0.00, "Partly cloudy", 34),
    (3, 1, 3, "2026-05-06", "18:00", 5.50, 41.00, 7, "Tempo felt controlled.", 72.0, 73.0, 52.0, 3.0, "S", 0.00, "Warm", 50),
    (3, 6, 1, "2026-05-10", "07:30", 4.00, 35.00, 5, "Gravel path easy run.", 63.0, 61.0, 58.0, 6.0, "NW", 0.00, "Clear", 40),
    (3, 1, 5, "2026-05-15", "07:45", 6.20, 45.00, 10, "10K race - all-out effort!", 66.0, 65.0, 48.0, 4.0, "W", 0.00, "Sunny", 42),
    (3, 4, 4, "2026-05-19", "17:00", 5.00, 36.50, 8, "Track - feeling fast.", 74.0, 76.0, 45.0, 2.0, "None", 0.00, "Hot", 55),
]

inserted = 0
for run in new_runs:
    try:
        add_run(*run)
        inserted += 1
    except Exception as e:
        print(f"Skipped: {e}")

conn.commit()
conn.close()
print(f"Inserted {inserted} new runs.")
