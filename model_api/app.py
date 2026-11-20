import pandas as pd
import joblib

from pathlib import Path
from flask import Flask, request, jsonify


# ==================================================
# PROJECT PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]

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
# FLASK APPLICATION
# ==================================================

app = Flask(__name__)


# ==================================================
# HEALTH CHECK API
# ==================================================

@app.route("/", methods=["GET"])
def home():

    return jsonify({
        "status": "success",
        "message": "SmartRetail AI Model API is running"
    })


@app.route("/health", methods=["GET"])
def health():

    return jsonify({
        "status": "healthy",
        "model": "HistGradientBoostingRegressor",
        "message": "Model loaded successfully"
    })


# ==================================================
# DEMAND FORECASTING FUNCTION
# ==================================================

def predict_demand(store_id, item_id, days=7):

    history_df = df[
        (df["store"] == store_id) &
        (df["item"] == item_id)
    ].sort_values("date")

    if len(history_df) < 14:

        raise ValueError(
            "At least 14 days of historical sales are required."
        )

    sales_history = history_df["sales"].tolist()

    last_date = history_df["date"].max()

    forecasts = []

    for i in range(1, days + 1):

        forecast_date = last_date + pd.Timedelta(days=i)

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

        input_df = pd.DataFrame(
            [input_data]
        )[features]

        prediction = float(
            model.predict(input_df)[0]
        )

        prediction = max(0, prediction)

        forecasts.append({

            "date": forecast_date.strftime("%Y-%m-%d"),

            "predicted_demand": round(prediction, 2)

        })

        sales_history.append(prediction)

    total_demand = sum(
        item["predicted_demand"]
        for item in forecasts
    )

    return {

        "store_id": store_id,

        "item_id": item_id,

        "last_historical_date": last_date.strftime("%Y-%m-%d"),

        "forecast_days": days,

        "forecasts": forecasts,

        "total_predicted_demand": round(total_demand, 2),

        "average_daily_demand": round(
            total_demand / days, 2
        )

    }


# ==================================================
# PREDICTION API
# ==================================================

@app.route("/predict", methods=["POST"])
def predict():

    try:

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return jsonify({
                "status": "error",
                "message": "Please send valid JSON."
            }), 400

        required_fields = ["store_id", "item_id"]

        for field in required_fields:

            if field not in data:

                return jsonify({
                    "status": "error",
                    "message": f"Missing required field: {field}"
                }), 400

        store_id = int(data["store_id"])

        item_id = int(data["item_id"])

        days = int(data.get("days", 7))

        if days < 1 or days > 30:

            return jsonify({
                "status": "error",
                "message": "Days must be between 1 and 30."
            }), 400

        if store_id not in df["store"].unique():

            return jsonify({
                "status": "error",
                "message": "Invalid store ID."
            }), 400

        if item_id not in df[
            df["store"] == store_id
        ]["item"].unique():

            return jsonify({
                "status": "error",
                "message": "Product not available in this store."
            }), 400

        result = predict_demand(
            store_id,
            item_id,
            days
        )

        return jsonify({
            "status": "success",
            "predictions": result
        }), 200

    except (ValueError, TypeError) as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 400

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# ==================================================
# GET AVAILABLE STORES
# ==================================================

@app.route("/stores", methods=["GET"])
def get_stores():

    stores = sorted(
        df["store"].dropna().unique().astype(int).tolist()
    )

    return jsonify({
        "status": "success",
        "stores": stores
    })


# ==================================================
# GET PRODUCTS FOR A STORE
# ==================================================

@app.route("/products/<int:store_id>", methods=["GET"])
def get_products(store_id):

    products = df[
        df["store"] == store_id
    ]["item"].dropna().unique()

    products = sorted(products.astype(int).tolist())

    if not products:

        return jsonify({
            "status": "error",
            "message": "Store not found."
        }), 404

    return jsonify({
        "status": "success",
        "store_id": store_id,
        "products": products
    })


# ==================================================
# RUN APPLICATION
# ==================================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )