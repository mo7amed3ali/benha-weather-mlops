import numpy as np
import pandas as pd

from src.config import (
    DAILY_VARIABLES,
    FORECAST_HORIZON,
    HISTORICAL_DATA_PATH,
    TARGET_COLS,
)

LAGS = [1, 2, 3, 5, 7, 14]
ROLLING_WINDOWS = [3, 7, 14]


def build_features(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """تضيف الميزات الزمنية (الموسمية + Lags + المتوسطات المتحركة) بدون Data Leakage."""
    df = df.sort_values("date").reset_index(drop=True).copy()
    new_cols = {}

    # 1. ميزات الموسمية الدائرية (sin / cos)
    day_of_year = df["date"].dt.dayofyear
    new_cols["day_sin"] = np.sin(2 * np.pi * day_of_year / 365.25)
    new_cols["day_cos"] = np.cos(2 * np.pi * day_of_year / 365.25)
    new_cols["month"] = df["date"].dt.month

    # 2. فرق الحرارة المحسوسة عن الحقيقية (يعكس الرطوبة والرياح)
    new_cols["feels_like_diff_max"] = (
        df["apparent_temperature_max"] - df["temperature_2m_max"]
    )

    # 3. الـ Lags (قيم الأيام اللي فاتت)
    for col in DAILY_VARIABLES:
        for lag in LAGS:
            new_cols[f"{col}_lag_{lag}"] = df[col].shift(lag)

    # 4. المتوسط المتحرك (Rolling Mean) للأعمدة الأساسية
    for col in TARGET_COLS + ["shortwave_radiation_sum"]:
        for window in ROLLING_WINDOWS:
            new_cols[f"{col}_roll_mean_{window}"] = df[col].rolling(window).mean()

    features_df = pd.concat([df, pd.DataFrame(new_cols, index=df.index)], axis=1)
    feature_cols = [c for c in features_df.columns if c != "date"]
    return features_df, feature_cols


def make_supervised_dataset(
    df: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, list[str], list[str]]:
    """تجهّز X (المدخلات) و y (توقعات الـ 7 أيام الجايين) للتدريب."""
    features_df, feature_cols = build_features(df)

    # إنشاء أعمدة الأهداف (Targets) من t+1 لحد t+7
    target_cols_dict = {}
    for h in range(1, FORECAST_HORIZON + 1):
        for col in TARGET_COLS:
            target_cols_dict[f"{col}_t+{h}"] = features_df[col].shift(-h)

    targets_df = pd.DataFrame(target_cols_dict, index=features_df.index)
    target_names = list(targets_df.columns)

    # مسح أول 14 صف (عشان الـ Lags فاضية) وآخر 7 صفوف (عشان المستقبل لسه مجاش)
    full_df = pd.concat([features_df[feature_cols], targets_df], axis=1).dropna()

    X = full_df[feature_cols]
    y = full_df[target_names]
    return X, y, feature_cols, target_names


if __name__ == "__main__":
    raw_df = pd.read_csv(HISTORICAL_DATA_PATH, parse_dates=["date"])
    X, y, feat_cols, target_cols = make_supervised_dataset(raw_df)
    print(f"X shape: {X.shape}  (rows, features)")
    print(f"y shape: {y.shape}  (rows, targets for {FORECAST_HORIZON} days)")