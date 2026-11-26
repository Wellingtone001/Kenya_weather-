import os
import pandas as pd
import plotly.express as px
import snowflake.connector
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Kenya Weather ETL Dashboard", page_icon="🌦️", layout="wide")


def get_secret(key: str) -> str | None:
    """Read from local .env first; fall back to Streamlit Cloud secrets."""
    value = os.getenv(key)
    if value:
        return value
    try:
        return st.secrets[key]
    except Exception:
        return None


def fetch_df(cursor, query: str) -> pd.DataFrame:
    """Execute SQL via native Snowflake cursor and return an uppercase-column DataFrame."""
    cursor.execute(query)
    rows = cursor.fetchall()
    columns = [col[0].upper() for col in cursor.description]
    return pd.DataFrame(rows, columns=columns)


@st.cache_data(ttl=600)
def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    conn = snowflake.connector.connect(
        user=get_secret("SNOWFLAKE_USER"),
        password=get_secret("SNOWFLAKE_PASSWORD"),
        account=get_secret("SNOWFLAKE_ACCOUNT"),
        warehouse=get_secret("SNOWFLAKE_WAREHOUSE"),
        database="KENYA_WEATHER_DW",
        schema="GOLD",
    )
    try:
        with conn.cursor() as cur:
            daily_df = fetch_df(cur, "SELECT * FROM VW_DAILY_CITY_WEATHER ORDER BY FORECAST_DATE, CITY")
            hourly_df = fetch_df(cur, "SELECT * FROM VW_HOURLY_TRENDS ORDER BY OBSERVATION_TIME")
    finally:
        conn.close()

    # Ensure numeric & datetime types are clean for Plotly
    for col in ["MIN_TEMP_C", "MAX_TEMP_C", "AVG_TEMP_C", "TOTAL_RAIN_MM", "MAX_WIND_KMH"]:
        if col in daily_df.columns:
            daily_df[col] = pd.to_numeric(daily_df[col], errors="coerce")

    for col in ["TEMPERATURE_C", "RAIN_MM", "HUMIDITY_PCT", "WIND_SPEED_KMH"]:
        if col in hourly_df.columns:
            hourly_df[col] = pd.to_numeric(hourly_df[col], errors="coerce")

    hourly_df["OBSERVATION_TIME"] = pd.to_datetime(hourly_df["OBSERVATION_TIME"])
    return daily_df, hourly_df


st.title(" Kenya Automated Weather Data Pipeline")
st.caption("Live Snowflake Gold Layer • Automated daily via Python & GitHub Actions")

daily_df, hourly_df = load_data()

# Sidebar City Filter
cities = sorted(daily_df["CITY"].dropna().unique())
selected_cities = st.sidebar.multiselect("Filter Cities", cities, default=cities)

if not selected_cities:
    st.warning("Please select at least one city in the sidebar to view charts.")
    st.stop()

filtered_daily = daily_df[daily_df["CITY"].isin(selected_cities)]
filtered_hourly = hourly_df[hourly_df["CITY"].isin(selected_cities)]

# Top KPI Cards
col1, col2, col3, col4 = st.columns(4)
hottest = filtered_daily.loc[filtered_daily["MAX_TEMP_C"].idxmax()]
wettest = filtered_daily.loc[filtered_daily["TOTAL_RAIN_MM"].idxmax()]
last_sync = pd.to_datetime(daily_df["LAST_UPDATED_AT"]).max().strftime("%Y-%m-%d %H:%M")

col1.metric("Cities Tracked", len(selected_cities))
col2.metric("Peak Temp (°C)", f"{hottest['MAX_TEMP_C']:.1f}°C", hottest["CITY"])
col3.metric("Max Daily Rain", f"{wettest['TOTAL_RAIN_MM']:.1f} mm", wettest["CITY"])
col4.metric("Last Pipeline Sync", last_sync)

st.divider()

# Charts
left_col, right_col = st.columns(2)

with left_col:
    st.subheader("Hourly Temperature Forecast (°C)")
    fig_temp = px.line(
        filtered_hourly,
        x="OBSERVATION_TIME",
        y="TEMPERATURE_C",
        color="CITY",
        labels={"OBSERVATION_TIME": "Time (EAT)", "TEMPERATURE_C": "Temp (°C)"},
    )
    st.plotly_chart(fig_temp, use_container_width=True)

with right_col:
    st.subheader("Daily Rainfall & AgriTech Advisory (mm)")
    fig_rain = px.bar(
        filtered_daily,
        x="FORECAST_DATE",
        y="TOTAL_RAIN_MM",
        color="CITY",
        barmode="group",
        hover_data=["FARMING_ADVISORY"],
        labels={"FORECAST_DATE": "Date", "TOTAL_RAIN_MM": "Rainfall (mm)"},
    )
    st.plotly_chart(fig_rain, use_container_width=True)

# Gold Table Preview
st.subheader("Gold Layer: Daily City Summary Table")
st.dataframe(filtered_daily, use_container_width=True, hide_index=True)
