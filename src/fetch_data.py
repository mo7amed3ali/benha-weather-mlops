from datetime import date, timedelta
import pandas as pd
import requests

from src.config import (
    DAILY_VARIABLES,
    DATA_DIR,
    HISTORICAL_DATA_PATH,
    LATITUDE,
    LONGITUDE,
    TIMEZONE,
    YEARS_OF_HISTORY,
)

ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


def _fetch_from_url(url: str, params: dict) -> pd.DataFrame:
    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    daily = response.json()["daily"]
    df = pd.DataFrame(daily)
    df = df.rename(columns={"time": "date"})
    df["date"] = pd.to_datetime(df["date"])
    return df


def fetch_historical_data(start_date: date, end_date: date) -> pd.DataFrame:
    """يسحب الداتا التاريخية من Archive API."""
    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "daily": DAILY_VARIABLES,
        "timezone": TIMEZONE,
    }
    return _fetch_from_url(ARCHIVE_URL, params)


def fetch_recent_data(past_days: int = 10) -> pd.DataFrame:
    """يسحب آخر أيام لحد إمبارح لتغطية تأخير الـ Archive API."""
    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "past_days": past_days,
        "forecast_days": 0,
        "daily": DAILY_VARIABLES,
        "timezone": TIMEZONE,
    }
    df = _fetch_from_url(FORECAST_URL, params)
    yesterday = pd.Timestamp(date.today() - timedelta(days=1))
    return df[df["date"] <= yesterday]


def update_dataset() -> pd.DataFrame:
    """ينشئ ملف الداتا لأول مرة، أو يحدثه يومياً بالداتا الجديدة بس."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    yesterday = date.today() - timedelta(days=1)

    if HISTORICAL_DATA_PATH.exists():
        existing_df = pd.read_csv(HISTORICAL_DATA_PATH, parse_dates=["date"])
        recent_df = fetch_recent_data(past_days=10)
        combined = pd.concat([existing_df, recent_df], ignore_index=True)
    else:
        start_date = yesterday - timedelta(days=365 * YEARS_OF_HISTORY)
        archive_end = yesterday - timedelta(days=6)
        hist_df = fetch_historical_data(start_date, archive_end)
        recent_df = fetch_recent_data(past_days=10)
        combined = pd.concat([hist_df, recent_df], ignore_index=True)

    combined = (
        combined.drop_duplicates(subset=["date"], keep="last")
        .sort_values("date")
        .reset_index(drop=True)
    )
    combined.to_csv(HISTORICAL_DATA_PATH, index=False)
    print(f"Saved {len(combined)} rows -> {HISTORICAL_DATA_PATH}")
    print(f"Date range: {combined['date'].min().date()} to {combined['date'].max().date()}")
    return combined


if __name__ == "__main__":
    update_dataset()