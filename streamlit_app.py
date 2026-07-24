"""
Running Tracker - Streamlit Application
Author: Andre Macarini Mascarenhas
Database: running_tracker.db (SQLite)
"""

import streamlit as st
import sqlite3
import pandas as pd
import os
from datetime import date, time

# --- Database connection ---
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "running_tracker.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def calculate_run_metrics(distance_miles, duration_minutes):
    """Calculates pace and speed from distance and duration."""
    if distance_miles <= 0:
        raise ValueError("Distance must be greater than zero.")
    if duration_minutes <= 0:
        raise ValueError("Duration must be greater than zero.")
    pace_seconds = round((duration_minutes * 60) / distance_miles)
    pace_minutes = pace_seconds // 60
    remaining_seconds = pace_seconds % 60
    pace_text = f"{pace_minutes}:{remaining_seconds:02d}"
    speed_mph = distance_miles / (duration_minutes / 60)
    return pace_text, pace_seconds, round(speed_mph, 2)


def format_pace(seconds):
    """Format pace seconds to MM:SS string."""
    return f"{int(seconds)//60}:{int(seconds)%60:02d}"


# --- Page config ---
st.set_page_config(page_title="Running Tracker", page_icon="🏃", layout="wide")

# --- Sidebar ---
st.sidebar.title("🏃 Running Tracker")

# Quick Add button at the top of sidebar
st.sidebar.markdown("---")
if st.sidebar.button("⚡ Quick Add Run", use_container_width=True, type="primary"):
    st.session_state["page"] = "Quick Add Run"

st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigate",
    [
        "🏠 Dashboard",
        "🏆 Competition",
        "📋 Running History",
        "📈 Progress Over Time",
        "🏋️ By Workout Type",
        "🌡️ Temperature & Pace",
        "⛰️ Elevation & Pace",
        "🌧️ Tough Conditions",
        "➕ Full Add Run",
        "⚙️ Manage Data",
    ],
)

# Override page if quick add button was pressed
if "page" in st.session_state and st.session_state["page"] == "Quick Add Run":
    page = "⚡ Quick Add Run"
    del st.session_state["page"]

# =============================================================================
# Page: Quick Add Run (simplified, fast entry)
# =============================================================================
if page == "⚡ Quick Add Run":
    st.title("⚡ Quick Add Run")
    st.caption("Fast entry - just the essentials. Use 'Full Add Run' for weather data.")

    conn = get_connection()
    users = pd.read_sql_query("SELECT user_id, user_name FROM users ORDER BY user_name;", conn)
    routes = pd.read_sql_query("""
        SELECT r.route_id, r.route_name, s.surface_name
        FROM routes r JOIN surface_types s ON r.surface_type_id = s.surface_type_id
        ORDER BY r.route_name;
    """, conn)
    run_types = pd.read_sql_query("SELECT run_type_id, run_type_name FROM run_types ORDER BY run_type_name;", conn)
    conn.close()

    with st.form("quick_add", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            user_choice = st.selectbox("Who ran?", users["user_name"].tolist())
            route_labels = routes.apply(lambda r: f"{r['route_name']} ({r['surface_name']})", axis=1).tolist()
            route_choice = st.selectbox("Where?", route_labels)
            run_type_choice = st.selectbox("What type?", run_types["run_type_name"].tolist())

        with col2:
            run_date = st.date_input("When?", value=date.today())
            start_time = st.time_input("Start time?", value=time(7, 0))
            col_d, col_dur = st.columns(2)
            with col_d:
                distance = st.number_input("Miles", min_value=0.01, value=3.0, step=0.5, format="%.2f")
            with col_dur:
                duration = st.number_input("Minutes", min_value=0.1, value=25.0, step=1.0, format="%.1f")
            effort = st.slider("Effort (1-10)", 1, 10, 5)

        # Live pace preview
        if distance > 0 and duration > 0:
            p_text, p_sec, p_speed = calculate_run_metrics(distance, duration)
            st.markdown(f"### Pace: **{p_text} /mi** | Speed: **{p_speed} mph**")

        submitted = st.form_submit_button("🚀 Log It!", type="primary", use_container_width=True)

    if submitted:
        try:
            user_id = int(users[users["user_name"] == user_choice]["user_id"].iloc[0])
            route_idx = route_labels.index(route_choice)
            route_id = int(routes.iloc[route_idx]["route_id"])
            run_type_id = int(run_types[run_types["run_type_name"] == run_type_choice]["run_type_id"].iloc[0])
            pace_text, pace_seconds, speed_mph = calculate_run_metrics(distance, duration)

            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO runs (user_id, route_id, run_type_id, run_date, start_time,
                    distance_miles, duration_minutes, average_pace,
                    average_pace_seconds, average_speed_mph, perceived_effort)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
            """, (user_id, route_id, run_type_id, run_date.strftime("%Y-%m-%d"),
                  start_time.strftime("%H:%M"), distance, duration, pace_text,
                  pace_seconds, speed_mph, effort))
            run_id = cursor.lastrowid
            # Insert empty weather row
            cursor.execute("""
                INSERT INTO weather_conditions (run_id) VALUES (?);
            """, (run_id,))
            conn.commit()
            conn.close()
            st.success(f"🎉 Run logged! {distance} mi in {duration} min ({pace_text}/mi)")
            st.balloons()
        except Exception as e:
            st.error(f"Error: {e}")

# =============================================================================
# Page: Dashboard
# =============================================================================
elif page == "🏠 Dashboard":
    st.title("📊 Dashboard")
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM run_summary ORDER BY run_date DESC;", conn)
    conn.close()

    if df.empty:
        st.info("No runs recorded yet!")
    else:
        # Top metrics
        col1, col2, col3, col4, col5 = st.columns(5)
        col1.metric("Total Runs", len(df))
        col2.metric("Total Miles", f"{df['distance_miles'].sum():.1f}")
        total_hrs = df['duration_minutes'].sum() / 60
        col3.metric("Total Hours", f"{total_hrs:.1f}")
        avg_pace = df["average_pace_seconds"].mean()
        col4.metric("Avg Pace", format_pace(avg_pace) + " /mi")
        col5.metric("Runners", df["user_name"].nunique())

        st.divider()

        # Weekly mileage
        st.subheader("📅 Weekly Mileage")
        weekly = df.copy()
        weekly["run_date"] = pd.to_datetime(weekly["run_date"])
        weekly["week"] = weekly["run_date"].dt.to_period("W").apply(lambda r: r.start_time)
        weekly_by_user = weekly.groupby(["week", "user_name"])["distance_miles"].sum().reset_index()
        weekly_pivot = weekly_by_user.pivot(index="week", columns="user_name", values="distance_miles").fillna(0)
        st.bar_chart(weekly_pivot)

        col_a, col_b = st.columns(2)
        with col_a:
            st.subheader("🏃 Runs by Type")
            type_counts = df["run_type_name"].value_counts()
            st.bar_chart(type_counts)
        with col_b:
            st.subheader("💪 Effort Distribution")
            effort_counts = df["perceived_effort"].value_counts().sort_index()
            st.bar_chart(effort_counts)

        st.subheader("🕐 Recent Activity")
        st.dataframe(
            df[["user_name", "run_date", "run_type_name", "route_name",
                "distance_miles", "average_pace", "perceived_effort"]].head(8),
            use_container_width=True,
        )

# =============================================================================
# Page: Competition
# =============================================================================
elif page == "🏆 Competition":
    st.title("🏆 Competition & Leaderboards")
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM run_summary;", conn)
    conn.close()

    if df.empty:
        st.info("No data yet!")
    else:
        df["run_date"] = pd.to_datetime(df["run_date"])

        # --- Overall Leaderboard ---
        st.header("🥇 Overall Leaderboard")
        leaderboard = df.groupby("user_name").agg(
            total_miles=("distance_miles", "sum"),
            total_runs=("run_id", "count"),
            avg_pace_sec=("average_pace_seconds", "mean"),
            fastest_pace=("average_pace_seconds", "min"),
            longest_run=("distance_miles", "max"),
            avg_effort=("perceived_effort", "mean"),
            total_duration=("duration_minutes", "sum"),
        ).reset_index()
        leaderboard["avg_pace"] = leaderboard["avg_pace_sec"].apply(format_pace)
        leaderboard["fastest_pace_fmt"] = leaderboard["fastest_pace"].apply(format_pace)
        leaderboard = leaderboard.sort_values("total_miles", ascending=False)

        # Podium display
        for i, (_, row) in enumerate(leaderboard.iterrows()):
            medal = ["🥇", "🥈", "🥉"][i] if i < 3 else f"#{i+1}"
            col1, col2, col3, col4, col5 = st.columns([1, 2, 2, 2, 2])
            col1.markdown(f"## {medal}")
            col2.metric(row["user_name"], f"{row['total_miles']:.1f} mi")
            col3.metric("Runs", int(row["total_runs"]))
            col4.metric("Avg Pace", row["avg_pace"] + "/mi")
            col5.metric("Fastest", row["fastest_pace_fmt"] + "/mi")

        st.divider()

        # --- Category Awards ---
        st.header("🎖️ Category Awards")
        col1, col2, col3 = st.columns(3)

        # Speed Demon
        fastest = df.loc[df["average_pace_seconds"].idxmin()]
        with col1:
            st.markdown("### ⚡ Speed Demon")
            st.markdown(f"**{fastest['user_name']}**")
            st.markdown(f"Fastest run: {fastest['average_pace']}/mi")
            st.markdown(f"({fastest['distance_miles']} mi on {fastest['run_date'].strftime('%b %d')})")

        # Distance King/Queen
        longest = df.loc[df["distance_miles"].idxmax()]
        with col2:
            st.markdown("### 🦁 Distance Champion")
            st.markdown(f"**{longest['user_name']}**")
            st.markdown(f"Longest run: {longest['distance_miles']} mi")
            st.markdown(f"({longest['run_date'].strftime('%b %d')} - {longest['route_name']})")

        # Iron Will (highest effort most frequently)
        most_hard = df[df["perceived_effort"] >= 8].groupby("user_name").size().reset_index(name="hard_runs")
        if not most_hard.empty:
            iron = most_hard.loc[most_hard["hard_runs"].idxmax()]
            with col3:
                st.markdown("### 🔥 Iron Will")
                st.markdown(f"**{iron['user_name']}**")
                st.markdown(f"{iron['hard_runs']} high-effort runs (8+)")

        st.divider()

        # --- Head-to-Head Comparison ---
        st.header("⚔️ Head-to-Head")
        runners = df["user_name"].unique().tolist()
        col1, col2 = st.columns(2)
        with col1:
            runner_a = st.selectbox("Runner A", runners, index=0)
        with col2:
            runner_b = st.selectbox("Runner B", runners, index=min(1, len(runners)-1))

        if runner_a != runner_b:
            a_data = df[df["user_name"] == runner_a]
            b_data = df[df["user_name"] == runner_b]

            metrics = {
                "Total Miles": (a_data["distance_miles"].sum(), b_data["distance_miles"].sum()),
                "Total Runs": (len(a_data), len(b_data)),
                "Avg Pace (sec/mi)": (a_data["average_pace_seconds"].mean(), b_data["average_pace_seconds"].mean()),
                "Fastest Pace (sec/mi)": (a_data["average_pace_seconds"].min(), b_data["average_pace_seconds"].min()),
                "Longest Run (mi)": (a_data["distance_miles"].max(), b_data["distance_miles"].max()),
                "Avg Effort": (a_data["perceived_effort"].mean(), b_data["perceived_effort"].mean()),
                "Top Speed (mph)": (a_data["average_speed_mph"].max(), b_data["average_speed_mph"].max()),
            }

            # Score: who wins each category
            a_wins = 0
            b_wins = 0
            comparison_rows = []
            for metric, (a_val, b_val) in metrics.items():
                # Lower is better for pace
                if "Pace" in metric:
                    winner = "A" if a_val < b_val else "B" if b_val < a_val else "Tie"
                else:
                    winner = "A" if a_val > b_val else "B" if b_val > a_val else "Tie"

                if winner == "A":
                    a_wins += 1
                elif winner == "B":
                    b_wins += 1

                icon = "🟢" if winner == "A" else "🔴" if winner == "B" else "⚪"
                comparison_rows.append({
                    "Metric": metric,
                    runner_a: f"{a_val:.1f}" if isinstance(a_val, float) else str(a_val),
                    runner_b: f"{b_val:.1f}" if isinstance(b_val, float) else str(b_val),
                    "Winner": icon,
                })

            # Score header
            scol1, scol2, scol3 = st.columns([2, 1, 2])
            with scol1:
                st.markdown(f"### {runner_a}")
                st.markdown(f"## {'🏆 ' if a_wins > b_wins else ''}{a_wins} wins")
            with scol2:
                st.markdown("### vs")
            with scol3:
                st.markdown(f"### {runner_b}")
                st.markdown(f"## {'🏆 ' if b_wins > a_wins else ''}{b_wins} wins")

            st.dataframe(pd.DataFrame(comparison_rows), use_container_width=True, hide_index=True)

            # Pace comparison over time
            st.subheader("📈 Pace Trend Comparison")
            a_pace = a_data[["run_date", "average_pace_seconds"]].rename(columns={"average_pace_seconds": runner_a}).set_index("run_date")
            b_pace = b_data[["run_date", "average_pace_seconds"]].rename(columns={"average_pace_seconds": runner_b}).set_index("run_date")
            combined = pd.concat([a_pace, b_pace], axis=1)
            st.line_chart(combined)

            # Cumulative miles race
            st.subheader("🏁 Mileage Race (Cumulative)")
            a_cum = a_data.sort_values("run_date")[["run_date", "distance_miles"]].copy()
            a_cum["cumulative"] = a_cum["distance_miles"].cumsum()
            a_cum = a_cum.rename(columns={"cumulative": runner_a}).set_index("run_date")[[runner_a]]

            b_cum = b_data.sort_values("run_date")[["run_date", "distance_miles"]].copy()
            b_cum["cumulative"] = b_cum["distance_miles"].cumsum()
            b_cum = b_cum.rename(columns={"cumulative": runner_b}).set_index("run_date")[[runner_b]]

            race = pd.concat([a_cum, b_cum], axis=1)
            st.area_chart(race)
        else:
            st.warning("Select two different runners to compare!")

        st.divider()

        # --- Monthly Mileage Race ---
        st.header("📊 Monthly Mileage Battle")
        monthly = df.copy()
        monthly["month"] = monthly["run_date"].dt.to_period("M").astype(str)
        monthly_by_user = monthly.groupby(["month", "user_name"])["distance_miles"].sum().reset_index()
        monthly_pivot = monthly_by_user.pivot(index="month", columns="user_name", values="distance_miles").fillna(0)
        st.bar_chart(monthly_pivot)

        # --- Consistency Streak ---
        st.header("🔥 Consistency (Runs per Week)")
        weekly_counts = df.copy()
        weekly_counts["week"] = weekly_counts["run_date"].dt.to_period("W").astype(str)
        wk_by_user = weekly_counts.groupby(["week", "user_name"]).size().reset_index(name="runs")
        wk_pivot = wk_by_user.pivot(index="week", columns="user_name", values="runs").fillna(0)
        st.line_chart(wk_pivot)

# =============================================================================
# Page: Running History
# =============================================================================
elif page == "📋 Running History":
    st.title("📋 Complete Running History")
    conn = get_connection()
    df = pd.read_sql_query("""
        SELECT run_id, user_name, run_date, start_time, run_type_name, route_name,
               surface_name, distance_miles, duration_minutes, average_pace,
               average_speed_mph, elevation_gain_ft, temperature_f, humidity_percent,
               wind_speed_mph, weather_description, perceived_effort, comments
        FROM run_summary ORDER BY run_date DESC, start_time DESC;
    """, conn)
    conn.close()

    # Filters
    with st.expander("🔍 Filters", expanded=True):
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            users = ["All"] + sorted(df["user_name"].unique().tolist())
            selected_user = st.selectbox("Runner", users)
        with col2:
            run_types = ["All"] + sorted(df["run_type_name"].unique().tolist())
            selected_type = st.selectbox("Run Type", run_types)
        with col3:
            routes = ["All"] + sorted(df["route_name"].unique().tolist())
            selected_route = st.selectbox("Route", routes)
        with col4:
            surfaces = ["All"] + sorted(df["surface_name"].unique().tolist())
            selected_surface = st.selectbox("Surface", surfaces)

        col5, col6, col7, col8 = st.columns(4)
        df["run_date"] = pd.to_datetime(df["run_date"])
        with col5:
            date_from = st.date_input("From", value=df["run_date"].min().date())
        with col6:
            date_to = st.date_input("To", value=df["run_date"].max().date())
        with col7:
            min_dist = st.number_input("Min Miles", min_value=0.0, value=0.0, step=0.5)
        with col8:
            max_dist = st.number_input("Max Miles", min_value=0.0, value=float(df["distance_miles"].max()), step=0.5)

    # Apply filters
    if selected_user != "All":
        df = df[df["user_name"] == selected_user]
    if selected_type != "All":
        df = df[df["run_type_name"] == selected_type]
    if selected_route != "All":
        df = df[df["route_name"] == selected_route]
    if selected_surface != "All":
        df = df[df["surface_name"] == selected_surface]
    df = df[(df["run_date"].dt.date >= date_from) & (df["run_date"].dt.date <= date_to)]
    df = df[(df["distance_miles"] >= min_dist) & (df["distance_miles"] <= max_dist)]

    # Summary
    if not df.empty:
        scol1, scol2, scol3, scol4 = st.columns(4)
        scol1.metric("Runs", len(df))
        scol2.metric("Total Miles", f"{df['distance_miles'].sum():.1f}")
        scol3.metric("Avg Distance", f"{df['distance_miles'].mean():.2f} mi")
        scol4.metric("Avg Speed", f"{df['average_speed_mph'].mean():.2f} mph")

    st.dataframe(df, use_container_width=True)

# =============================================================================
# Page: Progress Over Time
# =============================================================================
elif page == "📈 Progress Over Time":
    st.title("📈 Progress Over Time")
    conn = get_connection()
    users_df = pd.read_sql_query("SELECT user_name FROM users ORDER BY user_name;", conn)
    selected_user = st.selectbox("Select Runner", users_df["user_name"].tolist())

    df = pd.read_sql_query("""
        SELECT run_date, route_name, run_type_name, distance_miles, duration_minutes,
               average_pace, average_pace_seconds, average_speed_mph, perceived_effort
        FROM run_summary WHERE user_name = ? ORDER BY run_date;
    """, conn, params=(selected_user,))
    conn.close()

    if df.empty:
        st.info("No runs found.")
    else:
        type_filter = st.multiselect("Run Types", df["run_type_name"].unique().tolist(),
                                     default=df["run_type_name"].unique().tolist())
        df = df[df["run_type_name"].isin(type_filter)]
        df["run_date"] = pd.to_datetime(df["run_date"])

        st.dataframe(df, use_container_width=True)

        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Pace Over Time")
            st.line_chart(df.set_index("run_date")[["average_pace_seconds"]])
        with col2:
            st.subheader("Speed Over Time")
            st.line_chart(df.set_index("run_date")[["average_speed_mph"]])

        col3, col4 = st.columns(2)
        with col3:
            st.subheader("Cumulative Miles")
            cum = df[["run_date", "distance_miles"]].copy()
            cum["cumulative_miles"] = cum["distance_miles"].cumsum()
            st.area_chart(cum.set_index("run_date")[["cumulative_miles"]])
        with col4:
            st.subheader("Effort Trend")
            st.line_chart(df.set_index("run_date")[["perceived_effort"]])

        # Rolling averages
        if len(df) >= 3:
            st.subheader("3-Run Rolling Average Pace")
            rolling = df[["run_date", "average_pace_seconds"]].copy()
            rolling["rolling_pace"] = rolling["average_pace_seconds"].rolling(3).mean()
            rolling = rolling.dropna().set_index("run_date")
            st.line_chart(rolling[["average_pace_seconds", "rolling_pace"]])

# =============================================================================
# Page: By Workout Type
# =============================================================================
elif page == "🏋️ By Workout Type":
    st.title("🏋️ Performance by Workout Type")
    conn = get_connection()
    users_df = pd.read_sql_query("SELECT user_name FROM users ORDER BY user_name;", conn)
    user_options = ["All Runners"] + users_df["user_name"].tolist()
    selected_user = st.selectbox("Runner", user_options)

    where = "" if selected_user == "All Runners" else "WHERE user_name = ?"
    params = () if selected_user == "All Runners" else (selected_user,)

    df = pd.read_sql_query(f"""
        SELECT run_type_name,
               COUNT(*) AS runs,
               ROUND(AVG(distance_miles), 2) AS avg_dist,
               ROUND(AVG(duration_minutes), 1) AS avg_dur,
               ROUND(AVG(average_pace_seconds), 1) AS avg_pace_sec,
               ROUND(AVG(average_speed_mph), 2) AS avg_speed,
               ROUND(AVG(perceived_effort), 1) AS avg_effort,
               ROUND(SUM(distance_miles), 1) AS total_mi
        FROM run_summary {where}
        GROUP BY run_type_name ORDER BY avg_pace_sec;
    """, conn, params=params)
    conn.close()

    st.dataframe(df, use_container_width=True)

    if not df.empty:
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Speed by Type")
            st.bar_chart(df.set_index("run_type_name")[["avg_speed"]])
        with col2:
            st.subheader("Effort by Type")
            st.bar_chart(df.set_index("run_type_name")[["avg_effort"]])
        st.subheader("Total Miles by Type")
        st.bar_chart(df.set_index("run_type_name")[["total_mi"]])

# =============================================================================
# Page: Temperature & Pace
# =============================================================================
elif page == "🌡️ Temperature & Pace":
    st.title("🌡️ Temperature Effect on Pace")
    conn = get_connection()
    users_df = pd.read_sql_query("SELECT user_name FROM users ORDER BY user_name;", conn)
    user_options = ["All Runners"] + users_df["user_name"].tolist()
    selected_user = st.selectbox("Runner", user_options)

    where = "WHERE temperature_f IS NOT NULL"
    params = ()
    if selected_user != "All Runners":
        where += " AND user_name = ?"
        params = (selected_user,)

    df = pd.read_sql_query(f"""
        SELECT CASE
            WHEN temperature_f < 40 THEN 'Below 40F'
            WHEN temperature_f < 55 THEN '40-54F'
            WHEN temperature_f < 70 THEN '55-69F'
            ELSE '70F+'
        END AS temp_range,
        COUNT(*) AS runs,
        ROUND(AVG(average_pace_seconds), 1) AS avg_pace_sec,
        ROUND(AVG(average_speed_mph), 2) AS avg_speed,
        ROUND(AVG(perceived_effort), 1) AS avg_effort
        FROM run_summary {where}
        GROUP BY temp_range ORDER BY MIN(temperature_f);
    """, conn, params=params)

    scatter = pd.read_sql_query(f"""
        SELECT temperature_f, average_pace_seconds, average_speed_mph,
               perceived_effort, run_type_name, user_name
        FROM run_summary {where};
    """, conn, params=params)
    conn.close()

    st.dataframe(df, use_container_width=True)
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Pace by Temp Range")
        if not df.empty:
            st.bar_chart(df.set_index("temp_range")[["avg_pace_sec"]])
    with col2:
        st.subheader("Effort by Temp Range")
        if not df.empty:
            st.bar_chart(df.set_index("temp_range")[["avg_effort"]])

    st.subheader("Temperature vs Pace (Each Run)")
    if not scatter.empty:
        st.scatter_chart(scatter, x="temperature_f", y="average_pace_seconds", color="run_type_name")

# =============================================================================
# Page: Elevation & Pace
# =============================================================================
elif page == "⛰️ Elevation & Pace":
    st.title("⛰️ Elevation vs Pace")
    conn = get_connection()
    users_df = pd.read_sql_query("SELECT user_name FROM users ORDER BY user_name;", conn)
    user_options = ["All Runners"] + users_df["user_name"].tolist()
    selected_user = st.selectbox("Runner", user_options)

    where = "" if selected_user == "All Runners" else "WHERE user_name = ?"
    params = () if selected_user == "All Runners" else (selected_user,)

    df = pd.read_sql_query(f"""
        SELECT user_name, run_date, route_name, surface_name, distance_miles,
               elevation_gain_ft, average_pace, average_pace_seconds,
               average_speed_mph, perceived_effort
        FROM run_summary {where} ORDER BY elevation_gain_ft DESC;
    """, conn, params=params)
    conn.close()

    st.dataframe(df, use_container_width=True)
    if not df.empty:
        st.subheader("Elevation vs Pace")
        st.scatter_chart(df, x="elevation_gain_ft", y="average_pace_seconds", color="surface_name", size="distance_miles")
        st.subheader("Elevation vs Effort")
        st.scatter_chart(df, x="elevation_gain_ft", y="perceived_effort", color="route_name")

# =============================================================================
# Page: Tough Conditions
# =============================================================================
elif page == "🌧️ Tough Conditions":
    st.title("🌧️ Runs in Tough Conditions")
    conn = get_connection()
    df = pd.read_sql_query("""
        SELECT user_name, run_date, route_name, run_type_name, distance_miles,
               average_pace, average_speed_mph, elevation_gain_ft, wind_speed_mph,
               precipitation_inches, weather_description, perceived_effort
        FROM run_summary
        WHERE wind_speed_mph >= 10 OR precipitation_inches > 0 OR elevation_gain_ft >= 300
        ORDER BY perceived_effort DESC, run_date;
    """, conn)
    conn.close()

    condition_filter = st.multiselect("Conditions", ["High Wind (10+ mph)", "Rain/Precip", "High Elevation (300+ ft)"],
                                      default=["High Wind (10+ mph)", "Rain/Precip", "High Elevation (300+ ft)"])
    filtered = pd.DataFrame()
    if "High Wind (10+ mph)" in condition_filter:
        filtered = pd.concat([filtered, df[df["wind_speed_mph"] >= 10]])
    if "Rain/Precip" in condition_filter:
        filtered = pd.concat([filtered, df[df["precipitation_inches"] > 0]])
    if "High Elevation (300+ ft)" in condition_filter:
        filtered = pd.concat([filtered, df[df["elevation_gain_ft"] >= 300]])
    filtered = filtered.drop_duplicates()

    st.dataframe(filtered, use_container_width=True)
    st.caption(f"{len(filtered)} tough runs found.")

# =============================================================================
# Page: Full Add Run (with all fields including weather)
# =============================================================================
elif page == "➕ Full Add Run":
    st.title("➕ Full Add Run")
    st.caption("Complete form with all fields including weather data.")

    conn = get_connection()
    users = pd.read_sql_query("SELECT user_id, user_name FROM users ORDER BY user_name;", conn)
    routes = pd.read_sql_query("""
        SELECT r.route_id, r.route_name, r.zip_code, r.elevation_gain_ft, s.surface_name
        FROM routes r JOIN surface_types s ON r.surface_type_id = s.surface_type_id ORDER BY r.route_name;
    """, conn)
    run_types = pd.read_sql_query("SELECT run_type_id, run_type_name, description FROM run_types ORDER BY run_type_name;", conn)
    conn.close()

    with st.form("full_add_run", clear_on_submit=True):
        st.subheader("🏃 Run Details")
        col1, col2, col3 = st.columns(3)
        with col1:
            user_choice = st.selectbox("Runner *", users["user_name"].tolist())
            route_labels = routes.apply(
                lambda r: f"{r['route_name']} - {r['surface_name']} ({r['zip_code']})", axis=1).tolist()
            route_choice = st.selectbox("Route *", route_labels)
            run_type_labels = run_types.apply(lambda r: f"{r['run_type_name']} - {r['description']}", axis=1).tolist()
            run_type_choice = st.selectbox("Run Type *", run_type_labels)
        with col2:
            run_date = st.date_input("Date *", value=date.today())
            start_time = st.time_input("Start Time *", value=time(7, 0))
            distance = st.number_input("Distance (mi) *", min_value=0.01, value=3.0, step=0.1, format="%.2f")
        with col3:
            duration = st.number_input("Duration (min) *", min_value=0.1, value=25.0, step=0.5, format="%.1f")
            effort = st.slider("Effort (1-10) *", 1, 10, 5)
            comments = st.text_area("Comments", placeholder="How did it feel?")

        if distance > 0 and duration > 0:
            p, ps, spd = calculate_run_metrics(distance, duration)
            st.info(f"**Pace: {p}/mi** | Speed: {spd} mph")

        st.divider()
        st.subheader("🌤️ Weather (optional)")
        col4, col5, col6 = st.columns(3)
        with col4:
            temperature = st.number_input("Temp (F)", value=None, format="%.1f")
            feels_like = st.number_input("Feels Like (F)", value=None, format="%.1f")
            humidity = st.number_input("Humidity (%)", min_value=0.0, max_value=100.0, value=None, format="%.1f")
        with col5:
            wind_speed = st.number_input("Wind (mph)", min_value=0.0, value=None, format="%.1f")
            wind_direction = st.selectbox("Wind Dir", ["", "N", "NE", "E", "SE", "S", "SW", "W", "NW", "None"])
            precipitation = st.number_input("Precip (in)", min_value=0.0, value=0.0, format="%.2f")
        with col6:
            weather_desc = st.text_input("Description", placeholder="e.g., Clear, Rainy")
            aqi = st.number_input("AQI", min_value=0, value=None)

        st.divider()
        submitted = st.form_submit_button("💾 Save Run", type="primary", use_container_width=True)

        if submitted:
            try:
                user_id = int(users[users["user_name"] == user_choice]["user_id"].iloc[0])
                route_idx = route_labels.index(route_choice)
                route_id = int(routes.iloc[route_idx]["route_id"])
                run_type_idx = run_type_labels.index(run_type_choice)
                run_type_id = int(run_types.iloc[run_type_idx]["run_type_id"])
                pace_text, pace_seconds, speed_mph = calculate_run_metrics(distance, duration)

                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO runs (user_id, route_id, run_type_id, run_date, start_time,
                        distance_miles, duration_minutes, average_pace, average_pace_seconds,
                        average_speed_mph, perceived_effort, comments)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                """, (user_id, route_id, run_type_id, run_date.strftime("%Y-%m-%d"),
                      start_time.strftime("%H:%M"), distance, duration, pace_text,
                      pace_seconds, speed_mph, effort, comments if comments else None))
                run_id = cursor.lastrowid
                cursor.execute("""
                    INSERT INTO weather_conditions (run_id, temperature_f, feels_like_f,
                        humidity_percent, wind_speed_mph, wind_direction, precipitation_inches,
                        weather_description, air_quality_index)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
                """, (run_id, temperature, feels_like, humidity, wind_speed,
                      wind_direction if wind_direction else None, precipitation,
                      weather_desc if weather_desc else None, aqi))
                conn.commit()
                conn.close()
                st.success(f"Run saved! ID: {run_id} | {distance} mi | {pace_text}/mi | {speed_mph} mph")
            except Exception as e:
                st.error(f"Error: {e}")

# =============================================================================
# Page: Manage Data
# =============================================================================
elif page == "⚙️ Manage Data":
    st.title("⚙️ Manage Data")
    tab1, tab2, tab3 = st.tabs(["Add User", "Add Route", "Delete Run"])

    with tab1:
        with st.form("add_user"):
            new_user = st.text_input("User Name")
            if st.form_submit_button("Add User") and new_user.strip():
                try:
                    conn = get_connection()
                    conn.execute("INSERT INTO users (user_name) VALUES (?);", (new_user.strip(),))
                    conn.commit()
                    conn.close()
                    st.success(f"Added '{new_user.strip()}'!")
                except sqlite3.IntegrityError:
                    st.error("User already exists.")

    with tab2:
        conn = get_connection()
        surfaces = pd.read_sql_query("SELECT surface_type_id, surface_name FROM surface_types;", conn)
        conn.close()
        with st.form("add_route"):
            route_name = st.text_input("Route Name")
            surface_choice = st.selectbox("Surface", surfaces["surface_name"].tolist())
            zip_code = st.text_input("Zip Code")
            elevation = st.number_input("Elevation Gain (ft)", min_value=0.0, value=0.0)
            if st.form_submit_button("Add Route") and route_name.strip() and zip_code.strip():
                try:
                    sid = int(surfaces[surfaces["surface_name"] == surface_choice]["surface_type_id"].iloc[0])
                    conn = get_connection()
                    conn.execute("INSERT INTO routes (surface_type_id, zip_code, route_name, elevation_gain_ft) VALUES (?, ?, ?, ?);",
                                 (sid, zip_code.strip(), route_name.strip(), elevation))
                    conn.commit()
                    conn.close()
                    st.success(f"Route '{route_name.strip()}' added!")
                except sqlite3.IntegrityError as e:
                    st.error(f"Error: {e}")

    with tab3:
        conn = get_connection()
        runs_df = pd.read_sql_query("""
            SELECT run_id, user_name, run_date, route_name, distance_miles, average_pace
            FROM run_summary ORDER BY run_date DESC;
        """, conn)
        conn.close()
        if runs_df.empty:
            st.info("No runs.")
        else:
            options = runs_df.apply(
                lambda r: f"ID {r['run_id']}: {r['user_name']} - {r['run_date']} - {r['route_name']} ({r['distance_miles']}mi)",
                axis=1).tolist()
            selected = st.selectbox("Select Run", options)
            if st.button("Delete Run", type="primary"):
                rid = int(selected.split(":")[0].replace("ID ", ""))
                conn = get_connection()
                conn.execute("DELETE FROM runs WHERE run_id = ?;", (rid,))
                conn.commit()
                conn.close()
                st.success(f"Deleted run ID {rid}!")
                st.rerun()
