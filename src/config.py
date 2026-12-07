from pathlib import Path

# مسارات المشروع
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"

HISTORICAL_DATA_PATH = DATA_DIR / "historical_weather.csv"
PREDICTIONS_PATH = DATA_DIR / "predictions.csv"
METRICS_PATH = DATA_DIR / "metrics.csv"
MODEL_PATH = MODELS_DIR / "weather_model.pkl"

# إعدادات المدينة (بنها)
CITY_NAME = "Benha"
LATITUDE = 30.4660
LONGITUDE = 31.1848
TIMEZONE = "Africa/Cairo"

# إعدادات الداتا والتوقع
YEARS_OF_HISTORY = 5
FORECAST_HORIZON = 7

# الأعمدة اليومية من Open-Meteo API
DAILY_VARIABLES = [
    "temperature_2m_max",
    "temperature_2m_min",
    "apparent_temperature_max",
    "apparent_temperature_min",
    "precipitation_sum",
    "wind_speed_10m_max",
    "shortwave_radiation_sum",
]

# القيم اللي الموديل هيتوقعها
TARGET_COLS = [
    "temperature_2m_max",
    "temperature_2m_min",
    "precipitation_sum",
]