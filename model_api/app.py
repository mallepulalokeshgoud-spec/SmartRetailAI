import pandas as pd
import joblib
from pathlib import Path
from flask import Flask, request, jsonify
from flask_swagger_ui import get_swaggerui_blueprint

# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = BASE_DIR / "dataset" / "processed_data.csv"

MODEL_PATH = BASE_DIR / "models" / "hist_gradient_boosting_model.pkl"

FEATURE_PATH = BASE_DIR / "models" / "hist_gradient_boosting_features.pkl"


# --------------------------------------------------
# LOAD HIST GRADIENT BOOSTING MODEL AND DATA
# --------------------------------------------------

model = joblib.load(MODEL_PATH)

features = joblib.load(FEATURE_PATH)

df = pd.read_csv(DATA_PATH)

df["date"] = pd.to_datetime(df["date"])

df = df.sort_values(
    by=["store", "item", "date"]
).reset_index(drop=True)


# --------------------------------------------------
# FLASK APPLICATION
# --------------------------------------------------

app = Flask(__name__)


# --------------------------------------------------
# SWAGGER CONFIGURATION
# --------------------------------------------------

SWAGGER_URL = "/docs"

API_URL = "/openapi.json"

swaggerui_blueprint = get_swaggerui_blueprint(
    SWAGGER_URL,
    API_URL,
    config={
        "app_name": "SmartRetail AI Demand Forecasting API"
    }
)

app.register_blueprint(
    swaggerui_blueprint,
    url_prefix=SWAGGER_URL
)


# --------------------------------------------------
# HOME ROUTE
# --------------------------------------------------

@app.route("/", methods=["GET"])
def home():

    return jsonify({
        "status": "success",
        "message": "SmartRetail AI Model API is running",
        "model": "HistGradientBoostingRegressor"
    })


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.route("/health", methods=["GET"])
def health():

    return jsonify({
        "status": "healthy",
        "message": "HistGradientBoosting model loaded successfully",
        "model": "HistGradientBoostingRegressor"
    })


# --------------------------------------------------
# DEMAND PREDICTION FUNCTION
# --------------------------------------------------

def predict_demand(store_id, item_id, days=7):

    history_df = df[
        (df["store"] == store_id) &
        (df["item"] == item_id)
    ].copy()

    history_df = history_df.sort_values("date")

    if len(history_df) < 14:

        raise ValueError(
            "Not enough historical data for prediction"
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

            "rolling_mean_7": sum(sales_history[-7:]) / 7,

            "rolling_mean_14": sum(sales_history[-14:]) / 14

        }

        input_df = pd.DataFrame([input_data])[features]

        prediction = model.predict(input_df)[0]

        prediction = max(0, prediction)

        prediction = round(float(prediction), 2)

        forecasts.append({

            "date": forecast_date.strftime("%Y-%m-%d"),

            "predicted_sales": prediction

        })

        sales_history.append(prediction)

    total_demand = round(

        sum(item["predicted_sales"] for item in forecasts), 2

    )

    average_demand = round(total_demand / days, 2)

    return {

        "store_id": store_id,

        "item_id": item_id,

        "last_historical_date": last_date.strftime("%Y-%m-%d"),

        "forecast_days": days,

        "forecasts": forecasts,

        "total_predicted_demand": total_demand,

        "average_daily_demand": average_demand

    }


# --------------------------------------------------
# PREDICTION API
# --------------------------------------------------

@app.route("/predict", methods=["POST"])
def predict():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({

            "status": "error",

            "message": "Please provide valid JSON input"

        }), 400

    if "store_id" not in data or "item_id" not in data:

        return jsonify({

            "status": "error",

            "message": "store_id and item_id are required"

        }), 400

    try:

        store_id = int(data["store_id"])

        item_id = int(data["item_id"])

        days = int(data.get("days", 7))

    except (ValueError, TypeError):

        return jsonify({

            "status": "error",

            "message": "store_id, item_id and days must be integers"

        }), 400

    if days < 1 or days > 30:

        return jsonify({

            "status": "error",

            "message": "days must be between 1 and 30"

        }), 400

    available_stores = df["store"].unique()

    if store_id not in available_stores:

        return jsonify({

            "status": "error",

            "message": "Invalid store_id"

        }), 404

    available_items = df[

        df["store"] == store_id

    ]["item"].unique()

    if item_id not in available_items:

        return jsonify({

            "status": "error",

            "message": "This item is not available in the selected store"

        }), 404

    try:

        result = predict_demand(

            store_id,

            item_id,

            days

        )

        return jsonify({

            "status": "success",

            "prediction": result

        })

    except Exception as e:

        return jsonify({

            "status": "error",

            "message": str(e)

        }), 500


# --------------------------------------------------
# AVAILABLE STORES
# --------------------------------------------------

@app.route("/stores", methods=["GET"])
def get_stores():

    stores = sorted(

        int(store) for store in df["store"].unique()

    )

    return jsonify({

        "status": "success",

        "stores": stores

    })


# --------------------------------------------------
# AVAILABLE PRODUCTS
# --------------------------------------------------

@app.route("/products/<int:store_id>", methods=["GET"])
def get_products(store_id):

    available_stores = df["store"].unique()

    if store_id not in available_stores:

        return jsonify({

            "status": "error",

            "message": "Invalid store ID"

        }), 404

    products = sorted(

        int(item)

        for item in df[

            df["store"] == store_id

        ]["item"].unique()

    )

    return jsonify({

        "status": "success",

        "store_id": store_id,

        "products": products

    })


# --------------------------------------------------
# OPENAPI DOCUMENTATION
# --------------------------------------------------

@app.route("/openapi.json", methods=["GET"])
def openapi():

    specification = {

        "openapi": "3.0.3",

        "info": {

            "title": "SmartRetail AI Demand Forecasting API",

            "description": (

                "API for retail product demand forecasting "

                "using a trained HistGradientBoostingRegressor model."

            ),

            "version": "1.0.0"

        },

        "servers": [

            {

                "url": "/"

            }

        ],

        "paths": {

            "/health": {

                "get": {

                    "summary": "Check model health",

                    "responses": {

                        "200": {

                            "description": "Model health status"

                        }

                    }

                }

            },

            "/stores": {

                "get": {

                    "summary": "Get available stores",

                    "responses": {

                        "200": {

                            "description": "List of available stores"

                        }

                    }

                }

            },

            "/products/{store_id}": {

                "get": {

                    "summary": "Get products available in a store",

                    "parameters": [

                        {

                            "name": "store_id",

                            "in": "path",

                            "required": True,

                            "schema": {

                                "type": "integer"

                            }

                        }

                    ],

                    "responses": {

                        "200": {

                            "description": "List of available products"

                        },

                        "404": {

                            "description": "Invalid store ID"

                        }

                    }

                }

            },

            "/predict": {

                "post": {

                    "summary": "Predict future product demand",

                    "description": (

                        "Predict demand for a selected store and item "

                        "for up to 30 future days using "

                        "HistGradientBoostingRegressor."

                    ),

                    "requestBody": {

                        "required": True,

                        "content": {

                            "application/json": {

                                "schema": {

                                    "type": "object",

                                    "required": [

                                        "store_id",

                                        "item_id"

                                    ],

                                    "properties": {

                                        "store_id": {

                                            "type": "integer",

                                            "example": 1

                                        },

                                        "item_id": {

                                            "type": "integer",

                                            "example": 1

                                        },

                                        "days": {

                                            "type": "integer",

                                            "default": 7,

                                            "minimum": 1,

                                            "maximum": 30,

                                            "example": 7

                                        }

                                    }

                                },

                                "example": {

                                    "store_id": 1,

                                    "item_id": 1,

                                    "days": 7

                                }

                            }

                        }

                    },

                    "responses": {

                        "200": {

                            "description": "Demand prediction results"

                        },

                        "400": {

                            "description": "Invalid input"

                        },

                        "404": {

                            "description": "Store or item not found"

                        },

                        "500": {

                            "description": "Prediction error"

                        }

                    }

                }

            }

        }

    }

    return jsonify(specification)


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":

    app.run(

        host="0.0.0.0",

        port=5000,

        debug=False

    )