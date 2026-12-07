import joblib
import numpy as np
import pandas as pd
from lightgbm import LGBMRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.multioutput import MultiOutputRegressor

from src.config import (
    FORECAST_HORIZON,
    HISTORICAL_DATA_PATH,
    MODEL_PATH,
    MODELS_DIR,
    TARGET_COLS,
)
from src.features import make_supervised_dataset


def build_model() -> MultiOutputRegressor:
    base_model = LGBMRegressor(
        n_estimators=200,
        learning_rate=0.05,
        num_leaves=31,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        verbosity=-1,
    )
    return MultiOutputRegressor(base_model, n_jobs=-1)


def train_and_evaluate() -> None:
    raw_df = pd.read_csv(HISTORICAL_DATA_PATH, parse_dates=["date"])
    X, y, feature_cols, target_names = make_supervised_dataset(raw_df)

    # 1. تقسيم زمني: آخر 365 يوم للاختبار والباقي للتدريب
    test_size = 365
    X_train, X_test = X.iloc[:-test_size], X.iloc[-test_size:]
    y_train, y_test = y.iloc[:-test_size], y.iloc[-test_size:]

    print(f"Training on {len(X_train)} days | Testing on {len(X_test)} days...")
    eval_model = build_model()
    eval_model.fit(X_train, y_train)

    # 2. تقييم الدقة على سنة الاختبار
    y_pred = pd.DataFrame(
        eval_model.predict(X_test),
        index=y_test.index,
        columns=target_names,
    )

    # منع أي توقع سالب للمطر
    for col in target_names:
        if "precipitation" in col:
            y_pred[col] = np.clip(y_pred[col], 0, None)

    print("\n--- Evaluation MAE on Last 365 Days ---")
    for h in [1, 3, FORECAST_HORIZON]:
        max_mae = mean_absolute_error(
            y_test[f"temperature_2m_max_t+{h}"],
            y_pred[f"temperature_2m_max_t+{h}"],
        )
        min_mae = mean_absolute_error(
            y_test[f"temperature_2m_min_t+{h}"],
            y_pred[f"temperature_2m_min_t+{h}"],
        )
        rain_mae = mean_absolute_error(
            y_test[f"precipitation_sum_t+{h}"],
            y_pred[f"precipitation_sum_t+{h}"],
        )
        print(
            f"Day +{h}: Max Temp MAE = {max_mae:.2f}°C | "
            f"Min Temp MAE = {min_mae:.2f}°C | Rain MAE = {rain_mae:.2f} mm"
        )

    # 3. التدريب النهائي على كل الداتا وحفظ الموديل
    print("\nRetraining final model on all available data...")
    final_model = build_model()
    final_model.fit(X, y)

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    artifact = {
        "model": final_model,
        "feature_cols": feature_cols,
        "target_names": target_names,
        "target_cols": TARGET_COLS,
    }
    joblib.dump(artifact, MODEL_PATH)
    print(f"Saved model -> {MODEL_PATH}")


if __name__ == "__main__":
    train_and_evaluate()