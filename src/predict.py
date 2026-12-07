from datetime import date
import joblib
import numpy as np
import pandas as pd

from src.config import (
    DATA_DIR,
    FORECAST_HORIZON,
    HISTORICAL_DATA_PATH,
    METRICS_PATH,
    MODEL_PATH,
    PREDICTIONS_PATH,
)
from src.features import build_features


def generate_daily_forecast() -> pd.DataFrame:
    """يحمّل الموديل ويطلع توقعات الـ 7 أيام الجايين ويحفظها."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    artifact = joblib.load(MODEL_PATH)
    model = artifact["model"]
    feature_cols = artifact["feature_cols"]
    target_names = artifact["target_names"]

    raw_df = pd.read_csv(HISTORICAL_DATA_PATH, parse_dates=["date"])
    features_df, _ = build_features(raw_df)

    # آخر صف مسجل (إمبارح) هو اللي بنتوقع منه الـ 7 أيام الجايين
    latest_row = features_df.iloc[[-1]]
    last_data_date = latest_row["date"].iloc[0]
    X_latest = latest_row[feature_cols]

    preds = model.predict(X_latest)[0]
    preds_map = dict(zip(target_names, preds))

    run_date = pd.Timestamp(date.today())
    rows = []
    for h in range(1, FORECAST_HORIZON + 1):
        target_date = last_data_date + pd.Timedelta(days=h)
        rain_pred = float(np.clip(preds_map[f"precipitation_sum_t+{h}"], 0, None))
        rows.append(
            {
                "run_date": run_date.date().isoformat(),
                "target_date": target_date.date().isoformat(),
                "horizon_day": h,
                "pred_temp_max": round(float(preds_map[f"temperature_2m_max_t+{h}"]), 2),
                "pred_temp_min": round(float(preds_map[f"temperature_2m_min_t+{h}"]), 2),
                "pred_rain": round(rain_pred, 2),
            }
        )

    new_preds_df = pd.DataFrame(rows)

    if PREDICTIONS_PATH.exists():
        old_preds_df = pd.read_csv(PREDICTIONS_PATH)
        combined = pd.concat([old_preds_df, new_preds_df], ignore_index=True)
        combined = combined.drop_duplicates(
            subset=["run_date", "target_date"], keep="last"
        )
    else:
        combined = new_preds_df

    combined.to_csv(PREDICTIONS_PATH, index=False)
    print(f"Saved {len(new_preds_df)}-day forecast -> {PREDICTIONS_PATH}")
    print(new_preds_df.to_string(index=False))

    update_live_metrics(raw_df, combined)
    return new_preds_df


def update_live_metrics(raw_df: pd.DataFrame, preds_df: pd.DataFrame) -> None:
    """يقارن التوقعات القديمة اللي تاريخها عدى بالطقس الحقيقي ويحفظ الفرق."""
    actuals = raw_df[
        ["date", "temperature_2m_max", "temperature_2m_min", "precipitation_sum"]
    ].copy()
    actuals["target_date"] = actuals["date"].dt.strftime("%Y-%m-%d")

    merged = preds_df.merge(actuals, on="target_date", how="inner")
    if not merged.empty:
        merged["abs_err_max"] = (
            merged["pred_temp_max"] - merged["temperature_2m_max"]
        ).abs().round(2)
        merged["abs_err_min"] = (
            merged["pred_temp_min"] - merged["temperature_2m_min"]
        ).abs().round(2)
        cols = [
            "run_date",
            "target_date",
            "horizon_day",
            "pred_temp_max",
            "temperature_2m_max",
            "abs_err_max",
            "pred_temp_min",
            "temperature_2m_min",
            "abs_err_min",
        ]
        merged[cols].to_csv(METRICS_PATH, index=False)
        print(f"Updated live metrics ({len(merged)} evaluated rows) -> {METRICS_PATH}")
    else:
        empty_cols = [
            "run_date",
            "target_date",
            "horizon_day",
            "pred_temp_max",
            "temperature_2m_max",
            "abs_err_max",
            "pred_temp_min",
            "temperature_2m_min",
            "abs_err_min",
        ]
        pd.DataFrame(columns=empty_cols).to_csv(METRICS_PATH, index=False)
        print("No past predictions ready to evaluate yet (will populate starting tomorrow).")


if __name__ == "__main__":
    generate_daily_forecast()