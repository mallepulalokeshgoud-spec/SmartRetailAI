import math
import pandas as pd


def forecast_store_product(connection, user_id, store_id, product_id, forecast_days=7):
    """Forecast this user's product from its own recorded daily sales."""
    forecast_days = int(forecast_days)
    if not 1 <= forecast_days <= 30:
        raise ValueError("Forecast days must be between 1 and 30.")

    product = connection.execute(
        """SELECT p.id, p.name, p.current_stock, p.lead_time, p.store_id
           FROM store_products p JOIN stores s ON s.id=p.store_id
           WHERE p.id=? AND p.store_id=? AND p.user_id=? AND s.user_id=?""",
        (product_id, store_id, user_id, user_id),
    ).fetchone()
    if product is None:
        raise ValueError("Product not found in your selected store.")

    rows = connection.execute(
        """SELECT sale_date, SUM(quantity) AS quantity FROM sales
           WHERE user_id=? AND store_id=? AND product_id=?
           GROUP BY sale_date ORDER BY sale_date""",
        (user_id, store_id, product_id),
    ).fetchall()
    if len(rows) < 7:
        raise ValueError("At least 7 different days of sales history are required.")

    df = pd.DataFrame([dict(row) for row in rows])
    df["sale_date"] = pd.to_datetime(df["sale_date"], errors="raise")
    daily_sales = df.set_index("sale_date")["quantity"].sort_index()
    daily_sales = daily_sales.asfreq("D", fill_value=0)
    if len(daily_sales) < 7:
        raise ValueError("Not enough daily sales history to generate a forecast.")

    recent_7 = daily_sales.tail(7)
    recent_14 = daily_sales.tail(14)
    average_7 = float(recent_7.mean())
    average_14 = float(recent_14.mean())
    base_demand = (average_7 * 0.7) + (average_14 * 0.3)

    trend = 1.0
    if len(recent_14) >= 14:
        previous_week = float(recent_14.head(7).mean())
        if previous_week > 0:
            trend = max(0.8, min(average_7 / previous_week, 1.2))

    last_date = daily_sales.index.max()
    forecasts = []
    for day in range(1, forecast_days + 1):
        date = last_date + pd.Timedelta(days=day)
        demand = max(0.0, base_demand * (trend ** (day / 7)))
        forecasts.append({"date": date.strftime("%Y-%m-%d"),
                          "predicted_demand": round(demand, 2)})

    total = sum(x["predicted_demand"] for x in forecasts)
    return {
        "store_id": int(store_id), "product_id": int(product_id),
        "product_name": product["name"],
        "current_stock": int(product["current_stock"]),
        "lead_time": int(product["lead_time"]),
        "forecast_days": forecast_days, "forecasts": forecasts,
        "total_predicted_demand": round(total, 2),
        "average_daily_demand": round(total / forecast_days, 2),
        "forecast_method": "recent-sales moving average with capped trend",
        "history_days": int(len(daily_sales)),
    }


def analyze_store_stock(connection, user_id, store_id, product_id):
    forecast = forecast_store_product(connection, user_id, store_id, product_id, 30)
    stock = forecast["current_stock"]
    lead_time = forecast["lead_time"]
    expected = sum(x["predicted_demand"] for x in forecast["forecasts"][:lead_time])
    average_daily = forecast["average_daily_demand"]
    safety = average_daily * 0.5
    required = expected + safety
    order = max(0, math.ceil(required - stock))
    risk = "HIGH" if stock < expected else ("MEDIUM" if stock < required else "LOW")
    return {**forecast, "expected_demand": round(expected, 2),
            "safety_stock": round(safety, 2),
            "required_stock": round(required, 2),
            "recommended_order": order, "risk": risk, "risk_status": risk}
