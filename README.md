# 🌤️ Benha Automated Weather Forecasting (MLOps Pipeline)

[https://img.shields.io/badge/Python-3.11-blue?logo=python&logoColor=white]
[https://img.shields.io/badge/Model-LightGBM-green]
[https://img.shields.io/badge/CI%2FCD-GitHub%20Actions-2088FF?logo=github-actions&logoColor=white]
[https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B?logo=streamlit&logoColor=white]

An end-to-end automated Machine Learning & MLOps pipeline that continuously ingests daily weather data and generates **rolling 7-day weather forecasts** (Max Temperature, Min Temperature, and Rainfall) for **Benha, Egypt**—automatically updating every morning via GitHub Actions and tracking live Predicted vs. Actual accuracy over time.

🔗 **Live Dashboard:** https://lnkd.in/p/ertpJEvk

## ✨ Key Features

- **Automated Daily Pipeline (GitHub Actions):** Runs on a daily schedule (`04:00 UTC` / `06:00 AM Cairo`) to pull yesterday's actual weather, generate a fresh 7-day forecast, evaluate past predictions against actuals, and commit updated files automatically.
- **Zero-Gap Data Ingestion:** Combines 5 years of historical data (1,826+ daily records) from the **Open-Meteo Archive API** with recent daily observations from the **Open-Meteo Forecast API** to eliminate archive lag.
- **EDA-Driven Time-Series Feature Engineering:** Guided by correlation and ACF/PACF analysis (`notebooks/01_eda.ipynb`) to engineer **65 leak-free features**:
  - Cyclical seasonal encodings (`sin` / `cos` of day of year)
  - Multi-day lag features (`1, 2, 3, 5, 7, 14` days)
  - Rolling averages (`3, 7, 14` days) and apparent-vs-actual temperature differential
- **Direct Multi-Output Forecasting:** Uses `MultiOutputRegressor(LGBMRegressor)` to predict all 7 days ahead (`21` targets) simultaneously without recursive error compounding.
- **Interactive Weather-Reactive Dashboard:** Built with Streamlit and Plotly featuring dynamic animated weather scenes (`Auto`, `Hot`, `Mild`, `Cold`, `Rain`), interactive 7-day forecast cards, a 30-day Heat Strip, a 5-year Radial Climate Wheel, and live MAE monitoring.

## 📊 Model Evaluation (Chronological 365-Day Test Split)

Evaluated strictly on the most recent unseen **365 days** (full seasonal cycle) with zero shuffling:

| Forecast Horizon | Max Temp MAE | Min Temp MAE | Rainfall MAE |
| :--- | :---: | :---: | :---: |
| **Day +1 (Next Day)** | **1.42 °C** | **0.92 °C** | 0.18 mm |
| **Day +3** | **2.10 °C** | **1.18 °C** | 0.24 mm |
| **Day +7 (1 Week Ahead)** | **2.24 °C** | **1.41 °C** | 0.22 mm |

## 📁 Project Structure

```text
benha-weather-mlops/
├── .github/workflows/
│   └── daily_predict.yml        # Automated daily cron workflow
├── data/
│   ├── historical_weather.csv   # 5-year historical dataset (auto-updated daily)
│   ├── predictions.csv          # Rolling 7-day forecast history
│   └── metrics.csv              # Live Predicted vs. Actual error log
├── models/
│   └── weather_model.pkl        # Trained Multi-Output LightGBM artifact
├── notebooks/
│   └── 01_eda.ipynb             # Data quality, seasonality, correlation & ACF/PACF
├── src/
│   ├── config.py                # City coordinates, paths, and model settings
│   ├── fetch_data.py            # Incremental Open-Meteo data ingestion
│   ├── features.py              # Leak-free lag, rolling & cyclical feature engineering
│   ├── train.py                 # Chronological evaluation & final model training
│   └── predict.py               # Daily 7-day inference & live MAE evaluation
├── app.py                       # Interactive Streamlit dashboard
└── requirements.txt
```

## 🚀 Run Locally

```bash
git clone [https://github.com/mo7amed3ali/benha-weather-mlops.git](https://github.com/mo7amed3ali/benha-weather-mlops.git)
cd benha-weather-mlops
pip install -r requirements.txt
python -m src.fetch_data
python -m src.train
python -m src.predict
streamlit run app.py
```

## 🔮 Future Improvements (v2)

- Add atmospheric **surface pressure** and **cloud cover** features to detect sudden cold fronts earlier.
- Incorporate **spatial lag features** from upstream coastal cities (Alexandria / Matrouh) as leading indicators for incoming weather systems.
- Add automated monthly model retraining via GitHub Actions.
