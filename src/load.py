import os
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas
from dotenv import load_dotenv

load_dotenv()

def load_to_snowflake(df) -> None:
    """Idempotently merges transformed weather DataFrame into Snowflake."""
    conn = snowflake.connector.connect(
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        database=os.getenv("SNOWFLAKE_DATABASE"),
        schema=os.getenv("SNOWFLAKE_SCHEMA"),
    )

    try:
        df_to_load = df.copy()
        df_to_load["OBSERVATION_TIME"] = df_to_load["OBSERVATION_TIME"].dt.strftime("%Y-%m-%d %H:%M:%S")

        cursor = conn.cursor()
        cursor.execute("""
            CREATE TEMPORARY TABLE IF NOT EXISTS HOURLY_WEATHER_STAGE LIKE HOURLY_WEATHER;
        """)

        success, _, nrows, _ = write_pandas(
            conn=conn,
            df=df_to_load,
            table_name="HOURLY_WEATHER_STAGE",
            auto_create_table=False,
        )

        cursor.execute("""
            MERGE INTO HOURLY_WEATHER AS target
            USING HOURLY_WEATHER_STAGE AS source
            ON target.CITY = source.CITY
               AND target.OBSERVATION_TIME = source.OBSERVATION_TIME
            WHEN MATCHED THEN UPDATE SET
                target.TEMPERATURE_C = source.TEMPERATURE_C,
                target.HUMIDITY_PCT = source.HUMIDITY_PCT,
                target.RAIN_MM = source.RAIN_MM,
                target.WIND_SPEED_KMH = source.WIND_SPEED_KMH,
                target.INGESTED_AT = CURRENT_TIMESTAMP()
            WHEN NOT MATCHED THEN INSERT (
                CITY, LATITUDE, LONGITUDE, OBSERVATION_TIME,
                TEMPERATURE_C, HUMIDITY_PCT, RAIN_MM, WIND_SPEED_KMH
            ) VALUES (
                source.CITY, source.LATITUDE, source.LONGITUDE, source.OBSERVATION_TIME,
                source.TEMPERATURE_C, source.HUMIDITY_PCT, source.RAIN_MM, source.WIND_SPEED_KMH
            );
        """)
        print(f"[LOAD] Success: {success} | Upserted {nrows} rows into Snowflake (Zero Duplicates).")
    finally:
        conn.close()
