from src.extract import extract_weather_data
from src.transform import transform_weather_data
from src.load import load_to_snowflake

def run_pipeline():
    print("=== Starting Kenya Weather ETL Pipeline ===")
    raw_data = extract_weather_data()
    clean_df = transform_weather_data(raw_data)
    load_to_snowflake(clean_df)
    print("=== Pipeline Completed Successfully ===")

if __name__ == "__main__":
    run_pipeline()
