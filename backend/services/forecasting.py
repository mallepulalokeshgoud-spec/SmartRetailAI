import pandas as pd
import joblib

from pathlib import Path


# ==================================================
# PROJECT PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = BASE_DIR / "dataset" / "processed_data.csv"

MODEL_PATH = (
    BASE_DIR
    / "models"
    / "tuned_hist_gradient_boosting_model.pkl"
)

FEATURE_PATH = (
    BASE_DIR
    / "models"
    / "tuned_model_features.pkl"
)


# ==================================================
# LOAD TRAINED MODEL
# ==================================================

model = joblib.load(MODEL_PATH)

features = joblib.load(FEATURE_PATH)


# ==================================================
# LOAD HISTORICAL SALES DATA
# ==================================================

df = pd.read_csv(DATA_PATH)

df["date"] = pd.to_datetime(df["date"])

df = df.sort_values(
    ["store", "item", "date"]
).reset_index(drop=True)


# ==================================================
# RECURSIVE DEMAND FORECASTING
# ==================================================

def predict_demand(store_id, item_id, days=7):

    # Select historical records for selected product
    history_df = df[
        (df["store"] == store_id) &
        (df["item"] == item_id)
    ].sort_values("date")

    if len(history_df) < 14:

        raise ValueError(
            "At least 14 days of historical sales are required."
        )

    # Store historical sales in a list
    sales_history = history_df["sales"].tolist()

    # Find latest historical date
    last_date = history_df["date"].max()

    forecasts = []

    # Predict future demand one day at a time
    for i in range(1, days + 1):

        forecast_date = last_date + pd.Timedelta(days=i)

        # Create features
        input_data = {

            "store": store_id,

            "item": item_id,

            "year": forecast_date.year,

            "month": forecast_date.month,

            "day": forecast_date.day,

            "day_of_week": forecast_date.dayofweek,

            "lag_1": sales_history[-1],

            "lag_7": sales_history[-7],

            "lag_14": sales_history[-14],

            "rolling_mean_7": sum(
                sales_history[-7:]
            ) / 7,

            "rolling_mean_14": sum(
                sales_history[-14:]
            ) / 14

        }

        # Arrange features in trained model order
        input_df = pd.DataFrame(
            [input_data]
        )[features]

        # Predict demand
        prediction = float(
            model.predict(input_df)[0]
        )

        # Demand cannot be negative
        prediction = max(0, prediction)

        # Save forecast
        forecasts.append({

            "date": forecast_date.strftime("%Y-%m-%d"),

            "predicted_demand": round(
                prediction, 2
            )

        })

        # Add prediction to history
        # This enables recursive forecasting
        sales_history.append(prediction)

    # Prepare result
    total_demand = sum(
        item["predicted_demand"]
        for item in forecasts
    )

    return {

        "store_id": store_id,

        "item_id": item_id,

        "last_historical_date": last_date.strftime(
            "%Y-%m-%d"
        ),

        "forecast_days": days,

        "forecasts": forecasts,

        "total_predicted_demand": round(
            total_demand, 2
        ),

        "average_daily_demand": round(
            total_demand / days, 2
        )

    }


# ==================================================
# GET AVAILABLE STORES
# ==================================================

def get_stores():

    return sorted(
        df["store"].dropna().unique().astype(int).tolist()
    )


# ==================================================
# GET PRODUCTS FOR A STORE
# ==================================================

def get_products(store_id):

    products = df[
        df["store"] == store_id
    ]["item"].dropna().unique()

    return sorted(
        products.astype(int).tolist()
    )