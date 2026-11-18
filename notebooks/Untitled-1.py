# %%
import pandas as pd

df = pd.read_csv("../dataset/train.csv")

print("Dataset loaded successfully!")
print("Dataset shape:", df.shape)

df.head(10)

# %%
df.info()

# %%
print("Number of unique stores:", df["store"].nunique())

print("Number of unique products:", df["item"].nunique())

print("Number of unique dates:", df["date"].nunique())

# %%
df["sales"].describe()

# %%
df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y")

print(df.info())
print("Starting date:", df["date"].min())

print("Ending date:", df["date"].max())
print("Missing values:")
print(df.isnull().sum())

print("\nDuplicate rows:")
print(df.duplicated().sum())

# %%
total_sales = df["sales"].sum()

print("Total units sold:", total_sales)
average_sales = df["sales"].mean()

print("Average daily sales per store-product:", average_sales)
store_sales = df.groupby("store")["sales"].sum()

print(store_sales)
item_sales = df.groupby("item")["sales"].sum()

print(item_sales)

# %%
store_sales = df.groupby("store")["sales"].sum()

plt.figure(figsize=(10, 5))

bars = plt.bar(store_sales.index, store_sales.values)

plt.bar_label(bars, fmt="%.0f", padding=3)

plt.title("Total Sales by Store")
plt.xlabel("Store ID")
plt.ylabel("Total Units Sold")

plt.xticks(range(1, 11))
plt.tight_layout()
plt.show()

item_sales = df.groupby("item")["sales"].sum()

plt.figure(figsize=(14, 5))

bars = plt.bar(item_sales.index, item_sales.values)

plt.title("Total Sales by Product")
plt.xlabel("Product ID")
plt.ylabel("Total Units Sold")

plt.xticks(range(1, 51))
plt.tight_layout()
plt.show()

# %%
daily_sales = df.groupby("date")["sales"].sum()

print(daily_sales.head(10))
plt.figure(figsize=(15, 5))

plt.plot(daily_sales.index, daily_sales.values)

plt.title("Daily Sales Trend")
plt.xlabel("Date")
plt.ylabel("Total Units Sold")

plt.tight_layout()
plt.show()

# %%
monthly_sales = df.groupby(
    df["date"].dt.to_period("M")
)["sales"].sum()

print(monthly_sales.head(12))
plt.figure(figsize=(15, 5))

plt.plot(monthly_sales.index.astype(str), monthly_sales.values)

plt.title("Monthly Sales Trend")
plt.xlabel("Month")
plt.ylabel("Total Units Sold")

plt.xticks(rotation=90)
plt.tight_layout()
plt.show()

# %%
df["day_of_week"] = df["date"].dt.day_name()

print(df[["date", "day_of_week"]].head(10))
daily_sales = df.groupby("date")["sales"].sum()

daily_sales_df = daily_sales.reset_index()

daily_sales_df["day_of_week"] = daily_sales_df["date"].dt.day_name()

weekday_sales = daily_sales_df.groupby("day_of_week")["sales"].mean()

weekday_order = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
]

weekday_sales = weekday_sales.reindex(weekday_order)

print(weekday_sales)

# %%
plt.figure(figsize=(10, 5))

bars = plt.bar(weekday_sales.index, weekday_sales.values)

plt.bar_label(bars, fmt="%.0f", padding=3)

plt.title("Average Daily Sales by Weekday")
plt.xlabel("Day of Week")
plt.ylabel("Average Total Units Sold")

plt.xticks(rotation=30)
plt.tight_layout()
plt.show()
plt.figure(figsize=(10, 5))

bars = plt.bar(weekday_sales.index, weekday_sales.values)

plt.bar_label(bars, fmt="%.0f", padding=3)

plt.title("Average Daily Sales by Weekday")
plt.xlabel("Day of Week")
plt.ylabel("Average Total Units Sold")

plt.xticks(rotation=30)
plt.tight_layout()
plt.show()

# %%
df["month"] = df["date"].dt.month

print(df[["date", "month"]].head(10))

daily_sales = df.groupby("date")["sales"].sum()

daily_sales_df = daily_sales.reset_index()

daily_sales_df["month"] = daily_sales_df["date"].dt.month

monthly_average = daily_sales_df.groupby("month")["sales"].mean()

print(monthly_average)
plt.figure(figsize=(10, 5))

bars = plt.bar(monthly_average.index, monthly_average.values)

plt.bar_label(bars, fmt="%.0f", padding=3)

plt.title("Average Daily Sales by Month")
plt.xlabel("Month")
plt.ylabel("Average Daily Units Sold")

plt.xticks(range(1, 13))
plt.tight_layout()
plt.show()

# %%
yearly_sales = df.groupby(df["date"].dt.year)["sales"].sum()

print(yearly_sales)
plt.figure(figsize=(10, 5))

bars = plt.bar(yearly_sales.index, yearly_sales.values)

plt.bar_label(bars, fmt="%.0f", padding=3)

plt.title("Total Sales by Year")
plt.xlabel("Year")
plt.ylabel("Total Units Sold")

plt.xticks(yearly_sales.index)
plt.tight_layout()
plt.show()

# %%
plt.figure(figsize=(10, 5))

plt.hist(df["sales"], bins=30)

plt.title("Distribution of Product Sales")
plt.xlabel("Number of Units Sold")
plt.ylabel("Frequency")

plt.tight_layout()
plt.show()


plt.figure(figsize=(10, 4))

plt.boxplot(df["sales"])

plt.title("Boxplot of Product Sales")
plt.ylabel("Number of Units Sold")

plt.show()
print("Sales Distribution:")
print(df["sales"].describe())

print("\nNumber of zero-sales records:")
print((df["sales"] == 0).sum())

# %%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Load dataset
df = pd.read_csv("../dataset/train.csv")

print("Dataset loaded successfully!")
print("Dataset shape:", df.shape)

# Convert date column
df["date"] = pd.to_datetime(
    df["date"],
    format="%d-%m-%Y"
)

# Check data types
print("\nData Types:")
print(df.dtypes)

# Check missing values
print("\nMissing Values:")
print(df.isnull().sum())

# Check duplicates
print("\nDuplicate Records:", df.duplicated().sum())

# Sort dataset
df = df.sort_values(
    by=["store", "item", "date"]
).reset_index(drop=True)

# Final dataset check
print("\nFinal Dataset Shape:", df.shape)

print("\nFirst 10 Records:")
print(df.head(10))

# Save processed dataset
df.to_csv("../dataset/processed_data.csv", index=False)

print("\nPreprocessed dataset saved successfully!")

# %%
df["year"] = df["date"].dt.year
df["month"] = df["date"].dt.month
df["day"] = df["date"].dt.day
df["day_of_week"] = df["date"].dt.dayofweek

print(df.head())
df["lag_1"] = df.groupby(
    ["store", "item"]
)["sales"].shift(1)

df["lag_7"] = df.groupby(
    ["store", "item"]
)["sales"].shift(7)

df["lag_14"] = df.groupby(
    ["store", "item"]
)["sales"].shift(14)

print(df[["date", "store", "item", "sales",
    "lag_1", "lag_7", "lag_14"]].head(20))
df["rolling_mean_7"] = df.groupby(
    ["store", "item"]
)["sales"].transform(
    lambda x: x.shift(1).rolling(window=7).mean()
)

df["rolling_mean_14"] = df.groupby(
    ["store", "item"]
)["sales"].transform(
    lambda x: x.shift(1).rolling(window=14).mean()
)

print(df[["date", "store", "item", "sales",
    "rolling_mean_7", "rolling_mean_14"]].head(25))
print(df.isnull().sum())
df = df.dropna().reset_index(drop=True)

print("Dataset shape after removing missing values:", df.shape)
df.to_csv(
    "../dataset/feature_engineered_data.csv",
    index=False
)

print("Feature-engineered dataset saved successfully!")

# %%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.metrics import mean_squared_error
from sklearn.metrics import r2_score
df = pd.read_csv("../dataset/feature_engineered_data.csv")

df["date"] = pd.to_datetime(df["date"])

print("Dataset loaded successfully!")
print("Dataset shape:", df.shape)

df.head()
features = [
    "store",
    "item",
    "year",
    "month",
    "day",
    "day_of_week",
    "lag_1",
    "lag_7",
    "lag_14",
    "rolling_mean_7",
    "rolling_mean_14"
]

X = df[features]

y = df["sales"]

print("Input features shape:", X.shape)
print("Target shape:", y.shape)
train_data = df[df["date"] < "2017-10-01"]

test_data = df[df["date"] >= "2017-10-01"]

X_train = train_data[features]
y_train = train_data["sales"]

X_test = test_data[features]
y_test = test_data["sales"]

print("Training data:", X_train.shape)
print("Testing data:", X_test.shape)
model = RandomForestRegressor(
    n_estimators=100,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

print("Random Forest Model Trained Successfully!")
y_pred = model.predict(X_test)

print("Actual Sales:", list(y_test.head(10)))
print("Predicted Sales:", y_pred[:10])
mae = mean_absolute_error(y_test, y_pred)

mse = mean_squared_error(y_test, y_pred)

rmse = np.sqrt(mse)

r2 = r2_score(y_test, y_pred)

print("MODEL PERFORMANCE")
print("-------------------------")
print("MAE:", mae)
print("MSE:", mse)
print("RMSE:", rmse)
print("R2 Score:", r2)
comparison = pd.DataFrame({
    "Actual Sales": y_test.values[:20],
    "Predicted Sales": y_pred[:20]
})

print(comparison)
plt.figure(figsize=(12, 5))

plt.plot(
    y_test.values[:100],
    label="Actual Sales"
)

plt.plot(
    y_pred[:100],
    label="Predicted Sales"
)

plt.title("Actual vs Predicted Sales")
plt.xlabel("Records")
plt.ylabel("Units Sold")

plt.legend()
plt.tight_layout()
plt.show()

# %%
!pip install joblib

# %%
import joblib
import os
joblib.dump(
    model,
    "../models/demand_forecasting_model.pkl"
)

print("Model saved successfully!")
joblib.dump(
    features,
    "../models/model_features.pkl"
)

print("Model features saved successfully!")
loaded_model = joblib.load(
    "../models/demand_forecasting_model.pkl"
)

loaded_features = joblib.load(
    "../models/model_features.pkl"
)

print("Model loaded successfully!")
print("Features:", loaded_features)

# %%
# Load saved model
loaded_model = joblib.load(
    "../models/demand_forecasting_model.pkl"
)

# Predict using test data
predictions = loaded_model.predict(X_test)

print("First 10 predictions:")
print(predictions[:10])

# %%
# Compare Actual Sales and Predicted Sales

comparison = pd.DataFrame({
    "Actual Sales": y_test.values[:10],
    "Predicted Sales": predictions[:10]
})

print(comparison)
comparison["Error"] = (
    comparison["Actual Sales"] - comparison["Predicted Sales"]
)

comparison["Absolute Error"] = comparison["Error"].abs()

print(comparison)

# %%
import matplotlib.pyplot as plt

plt.figure(figsize=(10, 5))

plt.plot(
    range(1, 11),
    y_test.values[:10],
    marker='o',
    label='Actual Sales'
)

plt.plot(
    range(1, 11),
    predictions[:10],
    marker='o',
    label='Predicted Sales'
)

plt.title("Actual Sales vs Predicted Sales")
plt.xlabel("Product Record")
plt.ylabel("Sales")
plt.legend()
plt.grid()

plt.show()

# %%
# =====================================================
# SMARTRETAIL AI
# STEP 12: DECISION TREE REGRESSOR
# =====================================================

# 1. Import Libraries

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import joblib

from sklearn.tree import DecisionTreeRegressor

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)


# 2. Load Feature Engineered Dataset

df = pd.read_csv("../dataset/feature_engineered_data.csv")

df["date"] = pd.to_datetime(df["date"])

print("Dataset Loaded Successfully!")
print("Dataset Shape:", df.shape)


# 3. Select Features

features = [
    "store",
    "item",
    "year",
    "month",
    "day",
    "day_of_week",
    "lag_1",
    "lag_7",
    "lag_14",
    "rolling_mean_7",
    "rolling_mean_14"
]

X = df[features]
y = df["sales"]


# 4. Split Training and Testing Data

train_data = df[df["date"] < "2017-10-01"]

test_data = df[df["date"] >= "2017-10-01"]

X_train = train_data[features]
y_train = train_data["sales"]

X_test = test_data[features]
y_test = test_data["sales"]

print("\nTraining Records:", len(X_train))
print("Testing Records:", len(X_test))


# 5. Create Decision Tree Model

decision_tree_model = DecisionTreeRegressor(
    max_depth=20,
    min_samples_split=10,
    min_samples_leaf=5,
    random_state=42
)


# 6. Train the Model

print("\nTraining Decision Tree Model...")

decision_tree_model.fit(X_train, y_train)

print("Decision Tree Training Completed!")


# 7. Generate Predictions

dt_predictions = decision_tree_model.predict(X_test)

print("\nFIRST 10 DECISION TREE PREDICTIONS")

print(dt_predictions[:10])


# 8. Evaluate Decision Tree Model

dt_mae = mean_absolute_error(y_test, dt_predictions)

dt_mse = mean_squared_error(y_test, dt_predictions)

dt_rmse = np.sqrt(dt_mse)

dt_r2 = r2_score(y_test, dt_predictions)

print("\nDECISION TREE PERFORMANCE")
print("--------------------------------")

print("MAE:", dt_mae)
print("MSE:", dt_mse)
print("RMSE:", dt_rmse)
print("R2 Score:", dt_r2)


# 9. Load Previously Saved Random Forest Model

random_forest_model = joblib.load(
    "../models/demand_forecasting_model.pkl"
)

print("\nRandom Forest Model Loaded Successfully!")


# 10. Generate Random Forest Predictions

rf_predictions = random_forest_model.predict(X_test)


# 11. Evaluate Random Forest Model

rf_mae = mean_absolute_error(y_test, rf_predictions)

rf_mse = mean_squared_error(y_test, rf_predictions)

rf_rmse = np.sqrt(rf_mse)

rf_r2 = r2_score(y_test, rf_predictions)


# 12. Compare Both Models

comparison = pd.DataFrame({

    "Model": [
        "Decision Tree",
        "Random Forest"
    ],

    "MAE": [
        dt_mae,
        rf_mae
    ],

    "MSE": [
        dt_mse,
        rf_mse
    ],

    "RMSE": [
        dt_rmse,
        rf_rmse
    ],

    "R2 Score": [
        dt_r2,
        rf_r2
    ]

})

print("\nMODEL PERFORMANCE COMPARISON")
print("--------------------------------")

print(comparison)


# 13. Find Better Model Based on RMSE

if dt_rmse < rf_rmse:

    print("\nDecision Tree has lower RMSE.")

else:

    print("\nRandom Forest has lower RMSE.")


# 14. Save Decision Tree Model

joblib.dump(
    decision_tree_model,
    "../models/decision_tree_model.pkl"
)

print("\nDecision Tree Model Saved Successfully!")


# 15. Save Model Features

joblib.dump(
    features,
    "../models/decision_tree_features.pkl"
)

print("Decision Tree Features Saved Successfully!")


# 16. Actual vs Predicted Comparison

result = pd.DataFrame({

    "Actual Sales": y_test.values[:10],

    "Decision Tree Predictions": dt_predictions[:10],

    "Random Forest Predictions": rf_predictions[:10]

})

print("\nACTUAL VS PREDICTED SALES")

print(result)


# 17. Visualize Actual vs Predicted Sales

plt.figure(figsize=(12, 6))

plt.plot(
    range(1, 31),
    y_test.values[:30],
    marker="o",
    label="Actual Sales"
)

plt.plot(
    range(1, 31),
    dt_predictions[:30],
    marker="o",
    label="Decision Tree"
)

plt.plot(
    range(1, 31),
    rf_predictions[:30],
    marker="o",
    label="Random Forest"
)

plt.title("Actual vs Predicted Sales Comparison")

plt.xlabel("Records")

plt.ylabel("Sales")

plt.legend()

plt.grid()

plt.tight_layout()

plt.show()


print("\n===================================")
print("DECISION TREE STEP COMPLETED!")
print("===================================")

# %%
print(comparison.to_string(index=False))

# %%
# =====================================================
# SMARTRETAIL AI
# STEP 13: HISTGRADIENTBOOSTING REGRESSOR
# =====================================================

# 1. Import Libraries

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import joblib

from sklearn.ensemble import HistGradientBoostingRegressor

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)


# 2. Load Feature Engineered Dataset

df = pd.read_csv("../dataset/feature_engineered_data.csv")

df["date"] = pd.to_datetime(df["date"])

print("Dataset Loaded Successfully!")
print("Dataset Shape:", df.shape)


# 3. Select Features

features = [
    "store",
    "item",
    "year",
    "month",
    "day",
    "day_of_week",
    "lag_1",
    "lag_7",
    "lag_14",
    "rolling_mean_7",
    "rolling_mean_14"
]

X = df[features]
y = df["sales"]


# 4. Split Training and Testing Data

train_data = df[df["date"] < "2017-10-01"]

test_data = df[df["date"] >= "2017-10-01"]

X_train = train_data[features]
y_train = train_data["sales"]

X_test = test_data[features]
y_test = test_data["sales"]

print("\nTraining Records:", len(X_train))
print("Testing Records:", len(X_test))


# 5. Create HistGradientBoosting Model

hgb_model = HistGradientBoostingRegressor(
    max_iter=150,
    learning_rate=0.1,
    max_leaf_nodes=31,
    l2_regularization=1.0,
    random_state=42
)


# 6. Train the Model

print("\nTraining HistGradientBoosting Model...")

hgb_model.fit(X_train, y_train)

print("HistGradientBoosting Training Completed!")


# 7. Generate Predictions

hgb_predictions = hgb_model.predict(X_test)

print("\nFIRST 10 HISTGRADIENTBOOSTING PREDICTIONS")

print(hgb_predictions[:10])


# 8. Evaluate HistGradientBoosting Model

hgb_mae = mean_absolute_error(y_test, hgb_predictions)

hgb_mse = mean_squared_error(y_test, hgb_predictions)

hgb_rmse = np.sqrt(hgb_mse)

hgb_r2 = r2_score(y_test, hgb_predictions)

print("\nHISTGRADIENTBOOSTING PERFORMANCE")
print("--------------------------------")

print("MAE:", hgb_mae)
print("MSE:", hgb_mse)
print("RMSE:", hgb_rmse)
print("R2 Score:", hgb_r2)


# 9. Load Previously Saved Random Forest Model

random_forest_model = joblib.load(
    "../models/demand_forecasting_model.pkl"
)

rf_predictions = random_forest_model.predict(X_test)


# 10. Evaluate Random Forest Model

rf_mae = mean_absolute_error(y_test, rf_predictions)

rf_mse = mean_squared_error(y_test, rf_predictions)

rf_rmse = np.sqrt(rf_mse)

rf_r2 = r2_score(y_test, rf_predictions)


# 11. Load Previously Trained Decision Tree Model

decision_tree_model = joblib.load(
    "../models/decision_tree_model.pkl"
)

dt_predictions = decision_tree_model.predict(X_test)


# 12. Evaluate Decision Tree Model

dt_mae = mean_absolute_error(y_test, dt_predictions)

dt_mse = mean_squared_error(y_test, dt_predictions)

dt_rmse = np.sqrt(dt_mse)

dt_r2 = r2_score(y_test, dt_predictions)


# 13. Compare All Three Models

comparison = pd.DataFrame({

    "Model": [
        "Decision Tree",
        "Random Forest",
        "HistGradientBoosting"
    ],

    "MAE": [
        dt_mae,
        rf_mae,
        hgb_mae
    ],

    "MSE": [
        dt_mse,
        rf_mse,
        hgb_mse
    ],

    "RMSE": [
        dt_rmse,
        rf_rmse,
        hgb_rmse
    ],

    "R2 Score": [
        dt_r2,
        rf_r2,
        hgb_r2
    ]

})

print("\n======================================")
print("THREE MODEL PERFORMANCE COMPARISON")
print("======================================")

print(comparison.to_string(index=False))


# 14. Identify Best Model Based on RMSE

best_model_name = comparison.loc[
    comparison["RMSE"].idxmin(),
    "Model"
]

print("\nBEST MODEL BASED ON RMSE:", best_model_name)


# 15. Save HistGradientBoosting Model

joblib.dump(
    hgb_model,
    "../models/hist_gradient_boosting_model.pkl"
)

joblib.dump(
    features,
    "../models/hist_gradient_boosting_features.pkl"
)

print("\nHistGradientBoosting Model Saved Successfully!")


# 16. Actual vs Predicted Comparison

result = pd.DataFrame({

    "Actual Sales": y_test.values[:10],

    "Decision Tree": dt_predictions[:10],

    "Random Forest": rf_predictions[:10],

    "HistGradientBoosting": hgb_predictions[:10]

})

print("\nACTUAL VS PREDICTED SALES")

print(result.to_string(index=False))


# 17. Visualize Predictions

plt.figure(figsize=(13, 6))

plt.plot(
    range(1, 31),
    y_test.values[:30],
    marker="o",
    label="Actual Sales"
)

plt.plot(
    range(1, 31),
    dt_predictions[:30],
    marker="o",
    label="Decision Tree"
)

plt.plot(
    range(1, 31),
    rf_predictions[:30],
    marker="o",
    label="Random Forest"
)

plt.plot(
    range(1, 31),
    hgb_predictions[:30],
    marker="o",
    label="HistGradientBoosting"
)

plt.title("Actual vs Predicted Sales - Three Models")

plt.xlabel("Records")

plt.ylabel("Sales")

plt.legend()

plt.grid()

plt.tight_layout()

plt.show()


print("\n======================================")
print("HISTGRADIENTBOOSTING STEP COMPLETED!")
print("======================================")

# %%
# ============================================================
# SMARTRETAIL AI
# STEP 14: HYPERPARAMETER TUNING
# HISTGRADIENTBOOSTING REGRESSOR
# ============================================================

# 1. Import Libraries

import pandas as pd
import numpy as np
import joblib

from sklearn.ensemble import HistGradientBoostingRegressor

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)


# 2. Load Dataset

df = pd.read_csv("../dataset/feature_engineered_data.csv")

df["date"] = pd.to_datetime(df["date"])

print("Dataset Loaded Successfully!")
print("Dataset Shape:", df.shape)


# 3. Select Features

features = [
    "store",
    "item",
    "year",
    "month",
    "day",
    "day_of_week",
    "lag_1",
    "lag_7",
    "lag_14",
    "rolling_mean_7",
    "rolling_mean_14"
]

X = df[features]
y = df["sales"]


# 4. Create Training, Validation and Testing Data

# Training: Before August 2017
train_data = df[df["date"] < "2017-08-01"]

# Validation: August and September 2017
validation_data = df[
    (df["date"] >= "2017-08-01") &
    (df["date"] < "2017-10-01")
]

# Final Testing: October to December 2017
test_data = df[df["date"] >= "2017-10-01"]


X_train = train_data[features]
y_train = train_data["sales"]

X_val = validation_data[features]
y_val = validation_data["sales"]

X_test = test_data[features]
y_test = test_data["sales"]


print("\nDATA SPLIT")
print("------------------------------")
print("Training Records:", len(X_train))
print("Validation Records:", len(X_val))
print("Testing Records:", len(X_test))


# 5. Define Hyperparameter Combinations

parameter_combinations = [

    {
        "learning_rate": 0.05,
        "max_iter": 150,
        "max_leaf_nodes": 31,
        "max_depth": 8,
        "l2_regularization": 1.0
    },

    {
        "learning_rate": 0.1,
        "max_iter": 150,
        "max_leaf_nodes": 31,
        "max_depth": 8,
        "l2_regularization": 1.0
    },

    {
        "learning_rate": 0.05,
        "max_iter": 200,
        "max_leaf_nodes": 31,
        "max_depth": 10,
        "l2_regularization": 1.0
    },

    {
        "learning_rate": 0.1,
        "max_iter": 200,
        "max_leaf_nodes": 20,
        "max_depth": 8,
        "l2_regularization": 2.0
    },

    {
        "learning_rate": 0.08,
        "max_iter": 200,
        "max_leaf_nodes": 40,
        "max_depth": 10,
        "l2_regularization": 0.5
    }
]


# 6. Train and Evaluate Different Configurations

tuning_results = []

best_rmse = float("inf")
best_params = None

print("\nSTARTING HYPERPARAMETER TUNING...")


for i, params in enumerate(parameter_combinations):

    print(f"\nTraining Configuration {i + 1}")

    model = HistGradientBoostingRegressor(
        **params,
        random_state=42,
        early_stopping=False
    )

    model.fit(X_train, y_train)

    val_predictions = model.predict(X_val)

    mae = mean_absolute_error(
        y_val,
        val_predictions
    )

    mse = mean_squared_error(
        y_val,
        val_predictions
    )

    rmse = np.sqrt(mse)

    r2 = r2_score(
        y_val,
        val_predictions
    )

    tuning_results.append({

        "Configuration": i + 1,

        "Learning Rate": params["learning_rate"],

        "Max Iterations": params["max_iter"],

        "Max Leaf Nodes": params["max_leaf_nodes"],

        "Max Depth": params["max_depth"],

        "L2 Regularization": params["l2_regularization"],

        "MAE": mae,

        "RMSE": rmse,

        "R2 Score": r2

    })

    print("MAE:", mae)
    print("RMSE:", rmse)
    print("R2 Score:", r2)

    if rmse < best_rmse:

        best_rmse = rmse

        best_params = params


# 7. Display Tuning Results

tuning_table = pd.DataFrame(tuning_results)

print("\n====================================")
print("HYPERPARAMETER TUNING RESULTS")
print("====================================")

print(tuning_table.to_string(index=False))


# 8. Display Best Parameters

print("\nBEST HYPERPARAMETERS")
print("--------------------------------")

print(best_params)

print("\nBest Validation RMSE:", best_rmse)


# 9. Train Final Tuned Model Using All Pre-Test Data

print("\nTraining Final Tuned Model...")

final_train_data = df[df["date"] < "2017-10-01"]

X_final_train = final_train_data[features]

y_final_train = final_train_data["sales"]


tuned_model = HistGradientBoostingRegressor(
    **best_params,
    random_state=42,
    early_stopping=False
)

tuned_model.fit(
    X_final_train,
    y_final_train
)

print("Final Tuned Model Training Completed!")


# 10. Evaluate Tuned Model on Final Test Data

tuned_predictions = tuned_model.predict(X_test)

tuned_mae = mean_absolute_error(
    y_test,
    tuned_predictions
)

tuned_mse = mean_squared_error(
    y_test,
    tuned_predictions
)

tuned_rmse = np.sqrt(tuned_mse)

tuned_r2 = r2_score(
    y_test,
    tuned_predictions
)


print("\nTUNED MODEL PERFORMANCE")
print("--------------------------------")

print("MAE:", tuned_mae)

print("MSE:", tuned_mse)

print("RMSE:", tuned_rmse)

print("R2 Score:", tuned_r2)


# 11. Compare Original and Tuned HistGradientBoosting

original_model = joblib.load(
    "../models/hist_gradient_boosting_model.pkl"
)

original_predictions = original_model.predict(X_test)


original_mae = mean_absolute_error(
    y_test,
    original_predictions
)

original_rmse = np.sqrt(
    mean_squared_error(y_test, original_predictions)
)

original_r2 = r2_score(
    y_test,
    original_predictions
)


model_comparison = pd.DataFrame({

    "Model": [
        "Original HistGradientBoosting",
        "Tuned HistGradientBoosting"
    ],

    "MAE": [
        original_mae,
        tuned_mae
    ],

    "RMSE": [
        original_rmse,
        tuned_rmse
    ],

    "R2 Score": [
        original_r2,
        tuned_r2
    ]

})


print("\n====================================")
print("ORIGINAL VS TUNED MODEL")
print("====================================")

print(model_comparison.to_string(index=False))


# 12. Save Tuned Model Separately

joblib.dump(
    tuned_model,
    "../models/tuned_hist_gradient_boosting_model.pkl"
)

joblib.dump(
    features,
    "../models/tuned_model_features.pkl"
)

print("\nTuned Model Saved Successfully!")


# 13. Final Prediction Comparison

final_comparison = pd.DataFrame({

    "Actual Sales": y_test.values[:10],

    "Original Predictions": original_predictions[:10],

    "Tuned Predictions": tuned_predictions[:10]

})

print("\nFIRST 10 PREDICTIONS")

print(final_comparison.to_string(index=False))


print("\n====================================")
print("HYPERPARAMETER TUNING COMPLETED!")
print("====================================")

# %%
print("ALL HYPERPARAMETER TUNING RESULTS")
print(tuning_table.to_string(index=False))

print("\nORIGINAL VS TUNED MODEL")
print(model_comparison.to_string(index=False))

print("\nBEST PARAMETERS:")
print(best_params)

# %%
# =====================================================
# SMARTRETAIL AI
# STEP 15: FEATURE IMPORTANCE ANALYSIS
# =====================================================

# 1. Import Libraries

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import joblib

from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_squared_error


# 2. Load Feature Engineered Dataset

df = pd.read_csv("../dataset/feature_engineered_data.csv")

df["date"] = pd.to_datetime(df["date"])

print("Dataset Loaded Successfully!")
print("Dataset Shape:", df.shape)


# 3. Select Features

features = joblib.load(
    "../models/tuned_model_features.pkl"
)

print("\nSelected Features:")
print(features)


# 4. Prepare Testing Data

test_data = df[df["date"] >= "2017-10-01"]

X_test = test_data[features]

y_test = test_data["sales"]

print("\nTesting Records:", len(X_test))


# 5. Load Tuned Model

tuned_model = joblib.load(
    "../models/tuned_hist_gradient_boosting_model.pkl"
)

print("\nTuned Model Loaded Successfully!")


# 6. Select a Sample for Feature Importance

sample_size = min(10000, len(X_test))

X_sample = X_test.sample(
    n=sample_size,
    random_state=42
)

y_sample = y_test.loc[X_sample.index]

print("\nSample Records:", len(X_sample))


# 7. Calculate Permutation Feature Importance

print("\nCalculating Feature Importance...")

importance_result = permutation_importance(
    tuned_model,
    X_sample,
    y_sample,
    scoring="neg_root_mean_squared_error",
    n_repeats=3,
    random_state=42,
    n_jobs=-1
)

print("Feature Importance Calculation Completed!")


# 8. Create Feature Importance Table

importance_table = pd.DataFrame({

    "Feature": features,

    "Importance": importance_result.importances_mean,

    "Importance Std": importance_result.importances_std

})

importance_table = importance_table.sort_values(
    by="Importance",
    ascending=False
).reset_index(drop=True)


# 9. Display Feature Importance

print("\n====================================")
print("FEATURE IMPORTANCE RESULTS")
print("====================================")

print(importance_table.to_string(index=False))


# 10. Identify Most Important Feature

most_important_feature = importance_table.iloc[0]["Feature"]

print("\nMOST IMPORTANT FEATURE:")
print(most_important_feature)


# 11. Visualize Feature Importance

plt.figure(figsize=(12, 6))

plt.barh(
    importance_table["Feature"],
    importance_table["Importance"]
)

plt.title("Feature Importance - HistGradientBoosting")

plt.xlabel("Importance (Increase in RMSE)")

plt.ylabel("Features")

plt.gca().invert_yaxis()

plt.tight_layout()

plt.show()


# 12. Display Top 5 Important Features

print("\nTOP 5 IMPORTANT FEATURES")

print(
    importance_table.head(5).to_string(index=False)
)


print("\n====================================")
print("FEATURE IMPORTANCE ANALYSIS COMPLETED!")
print("====================================")

# %%
# ============================================
# STEP 16: TOMORROW'S PRODUCT DEMAND PREDICTION
# ============================================

import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt

# --------------------------------------------
# 1. Load historical sales data
# --------------------------------------------

df = pd.read_csv("../dataset/processed_data.csv")

# Convert date column into datetime format
df["date"] = pd.to_datetime(df["date"])

# Sort data
df = df.sort_values(["store", "item", "date"])

print("Dataset loaded successfully!")
print("Dataset shape:", df.shape)


# --------------------------------------------
# 2. Load the best trained model
# --------------------------------------------

model = joblib.load(
    "../models/tuned_hist_gradient_boosting_model.pkl"
)

features = joblib.load(
    "../models/tuned_model_features.pkl"
)

print("\nTuned model loaded successfully!")


# --------------------------------------------
# 3. Select store and product
# --------------------------------------------

store_id = 1
item_id = 1

# Filter sales history for selected store and product
product_data = df[
    (df["store"] == store_id) &
    (df["item"] == item_id)
].copy()

product_data = product_data.sort_values("date")

if len(product_data) < 14:
    raise ValueError("At least 14 days of historical data are required.")

print("\nSelected Store:", store_id)
print("Selected Product:", item_id)


# --------------------------------------------
# 4. Find tomorrow's date
# --------------------------------------------

latest_date = product_data["date"].max()

forecast_date = latest_date + pd.Timedelta(days=1)

print("\nLatest historical date:", latest_date.date())
print("Forecast date:", forecast_date.date())


# --------------------------------------------
# 5. Calculate features for tomorrow
# --------------------------------------------

sales = product_data["sales"].values

# Basic date features
year = forecast_date.year
month = forecast_date.month
day = forecast_date.day
day_of_week = forecast_date.dayofweek

# Lag features
lag_1 = sales[-1]
lag_7 = sales[-7]
lag_14 = sales[-14]

# Rolling mean features
rolling_mean_7 = np.mean(sales[-7:])
rolling_mean_14 = np.mean(sales[-14:])


# --------------------------------------------
# 6. Create input for prediction
# --------------------------------------------

input_data = pd.DataFrame([{
    "store": store_id,
    "item": item_id,
    "year": year,
    "month": month,
    "day": day,
    "day_of_week": day_of_week,
    "lag_1": lag_1,
    "lag_7": lag_7,
    "lag_14": lag_14,
    "rolling_mean_7": rolling_mean_7,
    "rolling_mean_14": rolling_mean_14
}])

# Ensure feature order matches model training
input_data = input_data[features]


# --------------------------------------------
# 7. Predict tomorrow's demand
# --------------------------------------------

prediction = model.predict(input_data)[0]

# Sales cannot be negative
prediction = max(0, prediction)

print("\n================================")
print(" TOMORROW'S DEMAND PREDICTION")
print("================================")

print("Store ID:", store_id)
print("Product ID:", item_id)
print("Forecast Date:", forecast_date.date())
print("Predicted Demand:", round(prediction, 2), "units")


# --------------------------------------------
# 8. Display prediction in a table
# --------------------------------------------

forecast_result = pd.DataFrame({
    "Store": [store_id],
    "Product": [item_id],
    "Forecast Date": [forecast_date.date()],
    "Predicted Demand": [round(prediction, 2)]
})

display(forecast_result)


# --------------------------------------------
# 9. Visualize last 30 days and prediction
# --------------------------------------------

last_30_days = product_data.tail(30)

plt.figure(figsize=(12, 5))

plt.plot(
    last_30_days["date"],
    last_30_days["sales"],
    marker="o",
    label="Actual Sales"
)

plt.scatter(
    forecast_date,
    prediction,
    color="red",
    s=120,
    label="Tomorrow's Predicted Demand"
)

plt.title(
    f"Demand Forecast - Store {store_id}, Product {item_id}"
)

plt.xlabel("Date")
plt.ylabel("Sales (Units)")

plt.xticks(rotation=45)
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()

# %%
# ============================================
# STEP 17: NEXT 7 DAYS DEMAND FORECASTING
# ============================================

import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt

# --------------------------------------------
# 1. Load historical sales data
# --------------------------------------------

df = pd.read_csv("../dataset/processed_data.csv")

df["date"] = pd.to_datetime(df["date"])

df = df.sort_values(["store", "item", "date"])

print("Dataset loaded successfully!")


# --------------------------------------------
# 2. Load the tuned model and features
# --------------------------------------------

model = joblib.load(
    "../models/tuned_hist_gradient_boosting_model.pkl"
)

features = joblib.load(
    "../models/tuned_model_features.pkl"
)

print("Tuned model loaded successfully!")


# --------------------------------------------
# 3. Select store and product
# --------------------------------------------

store_id = 1
item_id = 1

product_data = df[
    (df["store"] == store_id) &
    (df["item"] == item_id)
].copy()

product_data = product_data.sort_values("date")

if len(product_data) < 14:
    raise ValueError("At least 14 days of historical data are required.")

print("\nSelected Store:", store_id)
print("Selected Product:", item_id)


# --------------------------------------------
# 4. Prepare historical sales
# --------------------------------------------

latest_date = product_data["date"].max()

# Keep historical sales in a list.
# Future predictions will also be added to this list.

sales_history = product_data["sales"].tolist()

print("Latest Historical Date:", latest_date.date())


# --------------------------------------------
# 5. Predict the next 7 days
# --------------------------------------------

forecast_results = []

for i in range(1, 8):

    # Calculate the forecast date
    forecast_date = latest_date + pd.Timedelta(days=i)

    # Date features
    year = forecast_date.year
    month = forecast_date.month
    day = forecast_date.day
    day_of_week = forecast_date.dayofweek

    # Lag features
    lag_1 = sales_history[-1]
    lag_7 = sales_history[-7]
    lag_14 = sales_history[-14]

    # Rolling mean features
    rolling_mean_7 = np.mean(sales_history[-7:])
    rolling_mean_14 = np.mean(sales_history[-14:])

    # Create input data
    input_data = pd.DataFrame([{
        "store": store_id,
        "item": item_id,
        "year": year,
        "month": month,
        "day": day,
        "day_of_week": day_of_week,
        "lag_1": lag_1,
        "lag_7": lag_7,
        "lag_14": lag_14,
        "rolling_mean_7": rolling_mean_7,
        "rolling_mean_14": rolling_mean_14
    }])

    # Match training feature order
    input_data = input_data[features]

    # Predict demand
    prediction = model.predict(input_data)[0]

    # Sales cannot be negative
    prediction = max(0, prediction)

    # Store prediction
    forecast_results.append({
        "Date": forecast_date.date(),
        "Store": store_id,
        "Product": item_id,
        "Predicted Demand": round(prediction, 2)
    })

    # Add predicted sales to history.
    # The next day's prediction will use this value.
    sales_history.append(prediction)


# --------------------------------------------
# 6. Display 7-day forecast
# --------------------------------------------

forecast_df = pd.DataFrame(forecast_results)

print("\n===================================")
print(" NEXT 7 DAYS DEMAND FORECAST")
print("===================================")

display(forecast_df)


# --------------------------------------------
# 7. Calculate total predicted demand
# --------------------------------------------

total_demand = forecast_df["Predicted Demand"].sum()

average_demand = forecast_df["Predicted Demand"].mean()

print("\nTotal Predicted Demand:", round(total_demand, 2), "units")

print("Average Daily Demand:", round(average_demand, 2), "units")


# --------------------------------------------
# 8. Visualize 7-day forecast
# --------------------------------------------

plt.figure(figsize=(12, 5))

plt.plot(
    forecast_df["Date"],
    forecast_df["Predicted Demand"],
    marker="o",
    linewidth=2,
    label="Predicted Demand"
)

plt.title(
    f"Next 7 Days Demand Forecast - Store {store_id}, Product {item_id}"
)

plt.xlabel("Forecast Date")
plt.ylabel("Predicted Sales (Units)")

plt.xticks(rotation=45)
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()

# %%
# ================================================
# STEP 18: STORE-WISE AND PRODUCT-WISE ANALYSIS
# ================================================

import pandas as pd
import matplotlib.pyplot as plt

# --------------------------------
# 1. Load the dataset
# --------------------------------

df = pd.read_csv("../dataset/processed_data.csv")

df["date"] = pd.to_datetime(df["date"])

print("Dataset loaded successfully!")
print("Dataset shape:", df.shape)


# --------------------------------
# 2. Store-wise demand analysis
# --------------------------------

store_analysis = df.groupby("store").agg(
    total_sales=("sales", "sum"),
    average_daily_sales=("sales", "mean"),
    maximum_daily_sales=("sales", "max"),
    minimum_daily_sales=("sales", "min")
).reset_index()

store_analysis = store_analysis.sort_values(
    by="total_sales",
    ascending=False
)

print("\n================================")
print("STORE-WISE SALES ANALYSIS")
print("================================")

display(store_analysis)


# --------------------------------
# 3. Find highest and lowest stores
# --------------------------------

highest_store = store_analysis.iloc[0]

lowest_store = store_analysis.iloc[-1]

print("\nHighest Selling Store:")
print("Store ID:", highest_store["store"])
print("Total Sales:", highest_store["total_sales"])

print("\nLowest Selling Store:")
print("Store ID:", lowest_store["store"])
print("Total Sales:", lowest_store["total_sales"])


# --------------------------------
# 4. Store-wise sales visualization
# --------------------------------

plt.figure(figsize=(12, 5))

plt.bar(
    store_analysis["store"],
    store_analysis["total_sales"]
)

plt.title("Total Sales by Store")
plt.xlabel("Store ID")
plt.ylabel("Total Sales")

plt.xticks(store_analysis["store"])
plt.grid(axis="y")

plt.tight_layout()
plt.show()


# --------------------------------
# 5. Product-wise demand analysis
# --------------------------------

product_analysis = df.groupby("item").agg(
    total_sales=("sales", "sum"),
    average_daily_sales=("sales", "mean"),
    maximum_daily_sales=("sales", "max"),
    minimum_daily_sales=("sales", "min")
).reset_index()

product_analysis = product_analysis.sort_values(
    by="total_sales",
    ascending=False
)

print("\n================================")
print("PRODUCT-WISE SALES ANALYSIS")
print("================================")

display(product_analysis)


# --------------------------------
# 6. Find highest and lowest products
# --------------------------------

highest_product = product_analysis.iloc[0]

lowest_product = product_analysis.iloc[-1]

print("\nHighest Selling Product:")
print("Product ID:", highest_product["item"])
print("Total Sales:", highest_product["total_sales"])

print("\nLowest Selling Product:")
print("Product ID:", lowest_product["item"])
print("Total Sales:", lowest_product["total_sales"])


# --------------------------------
# 7. Top 10 selling products
# --------------------------------

top_10_products = product_analysis.head(10)

print("\n================================")
print("TOP 10 SELLING PRODUCTS")
print("================================")

display(top_10_products)


# --------------------------------
# 8. Bottom 10 selling products
# --------------------------------

bottom_10_products = product_analysis.tail(10)

print("\n================================")
print("BOTTOM 10 SELLING PRODUCTS")
print("================================")

display(bottom_10_products)


# --------------------------------
# 9. Top 10 products visualization
# --------------------------------

plt.figure(figsize=(12, 5))

plt.bar(
    top_10_products["item"].astype(str),
    top_10_products["total_sales"]
)

plt.title("Top 10 Best-Selling Products")
plt.xlabel("Product ID")
plt.ylabel("Total Sales")

plt.grid(axis="y")
plt.tight_layout()
plt.show()


# --------------------------------
# 10. Bottom 10 products visualization
# --------------------------------

plt.figure(figsize=(12, 5))

plt.bar(
    bottom_10_products["item"].astype(str),
    bottom_10_products["total_sales"]
)

plt.title("Bottom 10 Least-Selling Products")
plt.xlabel("Product ID")
plt.ylabel("Total Sales")

plt.grid(axis="y")
plt.tight_layout()
plt.show()


# --------------------------------
# 11. Overall sales summary
# --------------------------------

total_sales = df["sales"].sum()

average_sales = df["sales"].mean()

total_stores = df["store"].nunique()

total_products = df["item"].nunique()

print("\n================================")
print("OVERALL SALES SUMMARY")
print("================================")

print("Total Sales:", total_sales)
print("Average Sales per Store-Product-Day:", round(average_sales, 2))
print("Total Stores:", total_stores)
print("Total Products:", total_products)

print("\nSTORE AND PRODUCT ANALYSIS COMPLETED!")

# %%
# ================================================
# STEP 19: DEMAND TREND ANALYSIS AND VISUALIZATION
# ================================================

import pandas as pd
import matplotlib.pyplot as plt

# --------------------------------
# 1. Load dataset
# --------------------------------

df = pd.read_csv("../dataset/processed_data.csv")

df["date"] = pd.to_datetime(df["date"])

print("Dataset loaded successfully!")


# --------------------------------
# 2. Extract date information
# --------------------------------

df["year"] = df["date"].dt.year
df["month"] = df["date"].dt.month
df["day_of_week"] = df["date"].dt.dayofweek

# Day names
df["weekday_name"] = df["date"].dt.day_name()

# Month names
df["month_name"] = df["date"].dt.month_name()


# --------------------------------
# 3. Monthly sales analysis
# --------------------------------

monthly_sales = df.groupby("month").agg(
    total_sales=("sales", "sum"),
    average_sales=("sales", "mean")
).reset_index()

print("\n================================")
print("MONTHLY SALES ANALYSIS")
print("================================")

display(monthly_sales)


# --------------------------------
# 4. Find highest and lowest sales months
# --------------------------------

highest_month = monthly_sales.loc[
    monthly_sales["total_sales"].idxmax()
]

lowest_month = monthly_sales.loc[
    monthly_sales["total_sales"].idxmin()
]

print("\nHighest Sales Month:", highest_month["month"])
print("Total Sales:", highest_month["total_sales"])

print("\nLowest Sales Month:", lowest_month["month"])
print("Total Sales:", lowest_month["total_sales"])


# --------------------------------
# 5. Monthly sales visualization
# --------------------------------

plt.figure(figsize=(12, 5))

plt.plot(
    monthly_sales["month"],
    monthly_sales["total_sales"],
    marker="o"
)

plt.title("Total Sales by Month")
plt.xlabel("Month")
plt.ylabel("Total Sales")

plt.xticks(range(1, 13))
plt.grid(True)

plt.tight_layout()
plt.show()


# --------------------------------
# 6. Year-wise sales analysis
# --------------------------------

yearly_sales = df.groupby("year").agg(
    total_sales=("sales", "sum"),
    average_sales=("sales", "mean")
).reset_index()

print("\n================================")
print("YEAR-WISE SALES ANALYSIS")
print("================================")

display(yearly_sales)


# --------------------------------
# 7. Year-wise sales visualization
# --------------------------------

plt.figure(figsize=(10, 5))

plt.bar(
    yearly_sales["year"].astype(str),
    yearly_sales["total_sales"]
)

plt.title("Year-wise Total Sales")
plt.xlabel("Year")
plt.ylabel("Total Sales")

plt.grid(axis="y")
plt.tight_layout()
plt.show()


# --------------------------------
# 8. Weekday sales analysis
# --------------------------------

weekday_order = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday"
]

weekday_sales = df.groupby("weekday_name").agg(
    average_sales=("sales", "mean"),
    total_sales=("sales", "sum")
).reindex(weekday_order).reset_index()

print("\n================================")
print("WEEKDAY SALES ANALYSIS")
print("================================")

display(weekday_sales)


# --------------------------------
# 9. Weekday sales visualization
# --------------------------------

plt.figure(figsize=(12, 5))

plt.bar(
    weekday_sales["weekday_name"],
    weekday_sales["average_sales"]
)

plt.title("Average Sales by Weekday")
plt.xlabel("Weekday")
plt.ylabel("Average Sales")

plt.xticks(rotation=30)
plt.grid(axis="y")

plt.tight_layout()
plt.show()


# --------------------------------
# 10. Daily sales trend
# --------------------------------

daily_sales = df.groupby("date").agg(
    total_sales=("sales", "sum")
).reset_index()

print("\nDaily sales records:")
display(daily_sales.head())


plt.figure(figsize=(14, 5))

plt.plot(
    daily_sales["date"],
    daily_sales["total_sales"]
)

plt.title("Daily Total Sales Trend")
plt.xlabel("Date")
plt.ylabel("Total Sales")

plt.grid(True)
plt.tight_layout()
plt.show()


# --------------------------------
# 11. Overall demand trend summary
# --------------------------------

highest_weekday = weekday_sales.loc[
    weekday_sales["average_sales"].idxmax()
]

lowest_weekday = weekday_sales.loc[
    weekday_sales["average_sales"].idxmin()
]

print("\n================================")
print("DEMAND TREND SUMMARY")
print("================================")

print("Highest Demand Month:", highest_month["month"])
print("Lowest Demand Month:", lowest_month["month"])

print("Highest Average Sales Weekday:",
      highest_weekday["weekday_name"])

print("Lowest Average Sales Weekday:",
      lowest_weekday["weekday_name"])

print("\nDemand trend analysis completed!")

# %%
# ================================================
# STEP 20: STOCKOUT RISK ANALYSIS
# ================================================

import pandas as pd
import numpy as np
import joblib

# --------------------------------
# 1. Load historical dataset
# --------------------------------

df = pd.read_csv("../dataset/processed_data.csv")

df["date"] = pd.to_datetime(df["date"])

df = df.sort_values(["store", "item", "date"])

print("Dataset loaded successfully!")


# --------------------------------
# 2. Load trained AI model
# --------------------------------

model = joblib.load(
    "../models/tuned_hist_gradient_boosting_model.pkl"
)

features = joblib.load(
    "../models/tuned_model_features.pkl"
)

print("Trained model loaded successfully!")


# --------------------------------
# 3. Manager inputs
# --------------------------------

store_id = 1
item_id = 1

# Current available inventory
current_stock = 20

# Supplier delivery time in days
lead_time = 3

print("\n================================")
print("INVENTORY DETAILS")
print("================================")

print("Store ID:", store_id)
print("Product ID:", item_id)
print("Current Stock:", current_stock)
print("Supplier Lead Time:", lead_time, "days")


# --------------------------------
# 4. Get selected product history
# --------------------------------

product_data = df[
    (df["store"] == store_id) &
    (df["item"] == item_id)
].copy()

product_data = product_data.sort_values("date")

if len(product_data) < 14:
    raise ValueError("At least 14 days of historical sales are required.")

latest_date = product_data["date"].max()

sales_history = product_data["sales"].tolist()


# --------------------------------
# 5. Forecast demand during lead time
# --------------------------------

lead_time_forecasts = []

for i in range(1, lead_time + 1):

    forecast_date = latest_date + pd.Timedelta(days=i)

    # Date features
    year = forecast_date.year
    month = forecast_date.month
    day = forecast_date.day
    day_of_week = forecast_date.dayofweek

    # Lag features
    lag_1 = sales_history[-1]
    lag_7 = sales_history[-7]
    lag_14 = sales_history[-14]

    # Rolling mean features
    rolling_mean_7 = np.mean(sales_history[-7:])
    rolling_mean_14 = np.mean(sales_history[-14:])

    # Create model input
    input_data = pd.DataFrame([{
        "store": store_id,
        "item": item_id,
        "year": year,
        "month": month,
        "day": day,
        "day_of_week": day_of_week,
        "lag_1": lag_1,
        "lag_7": lag_7,
        "lag_14": lag_14,
        "rolling_mean_7": rolling_mean_7,
        "rolling_mean_14": rolling_mean_14
    }])

    input_data = input_data[features]

    # Predict demand
    prediction = model.predict(input_data)[0]

    prediction = max(0, prediction)

    lead_time_forecasts.append(prediction)

    # Add prediction to history for next day
    sales_history.append(prediction)


# --------------------------------
# 6. Calculate expected demand
# --------------------------------

expected_demand = sum(lead_time_forecasts)

average_daily_demand = np.mean(lead_time_forecasts)

print("\n================================")
print("LEAD TIME DEMAND FORECAST")
print("================================")

for day_number, demand in enumerate(lead_time_forecasts, start=1):
    print(
        f"Day {day_number} Predicted Demand:",
        round(demand, 2)
    )

print("\nExpected Demand During Lead Time:",
      round(expected_demand, 2))


# --------------------------------
# 7. Calculate safety stock
# --------------------------------

safety_stock = average_daily_demand * 0.5

print("\nSafety Stock:", round(safety_stock, 2))


# --------------------------------
# 8. Calculate required stock
# --------------------------------

required_stock = expected_demand + safety_stock

print("Required Stock:", round(required_stock, 2))


# --------------------------------
# 9. Calculate recommended order
# --------------------------------

recommended_order = max(
    0,
    required_stock - current_stock
)

recommended_order = int(np.ceil(recommended_order))

print("Recommended Order Quantity:", recommended_order)


# --------------------------------
# 10. Analyze stockout risk
# --------------------------------

if current_stock < expected_demand:

    risk_status = "HIGH RISK"

elif current_stock < required_stock:

    risk_status = "MEDIUM RISK"

else:

    risk_status = "LOW RISK"


# --------------------------------
# 11. Display final report
# --------------------------------

print("\n================================")
print("STOCKOUT RISK ANALYSIS REPORT")
print("================================")

print("Store ID:", store_id)
print("Product ID:", item_id)

print("Current Stock:", current_stock)

print("Expected Lead Time Demand:",
      round(expected_demand, 2))

print("Safety Stock:",
      round(safety_stock, 2))

print("Required Stock:",
      round(required_stock, 2))

print("Stockout Risk:", risk_status)

print("Recommended Order Quantity:",
      recommended_order, "units")


# --------------------------------
# 12. Create final report table
# --------------------------------

stock_report = pd.DataFrame({
    "Store": [store_id],
    "Product": [item_id],
    "Current Stock": [current_stock],
    "Expected Demand": [round(expected_demand, 2)],
    "Safety Stock": [round(safety_stock, 2)],
    "Required Stock": [round(required_stock, 2)],
    "Risk Status": [risk_status],
    "Recommended Order": [recommended_order]
})

display(stock_report)

print("\nStockout risk analysis completed!")

# %%
# =====================================================
# STEP 21: AUTOMATIC RESTOCK RECOMMENDATION
# =====================================================

import pandas as pd
import numpy as np
import joblib

# -----------------------------------------------------
# 1. Load historical sales dataset
# -----------------------------------------------------

df = pd.read_csv("../dataset/processed_data.csv")

df["date"] = pd.to_datetime(df["date"])

df = df.sort_values(["store", "item", "date"])

print("Dataset loaded successfully!")


# -----------------------------------------------------
# 2. Load trained AI model
# -----------------------------------------------------

model = joblib.load(
    "../models/tuned_hist_gradient_boosting_model.pkl"
)

features = joblib.load(
    "../models/tuned_model_features.pkl"
)

print("Trained AI model loaded successfully!")


# -----------------------------------------------------
# 3. Manager inputs
# -----------------------------------------------------

store_id = 1

# Common supplier delivery time
lead_time_days = 3

# IMPORTANT:
# Replace these example stock values with actual
# available inventory for each product.

inventory = pd.DataFrame({
    "item": range(1, 51),
    "current_stock": [20] * 50
})

print("\nSelected Store:", store_id)
print("Supplier Lead Time:", lead_time_days, "days")


# -----------------------------------------------------
# 4. Validate manager inputs
# -----------------------------------------------------

if lead_time_days <= 0:
    raise ValueError("Lead time must be greater than zero.")

if (inventory["current_stock"] < 0).any():
    raise ValueError("Current stock cannot be negative.")

if inventory["item"].duplicated().any():
    raise ValueError("Duplicate product IDs found in inventory.")

if inventory["current_stock"].isna().any():
    raise ValueError("Current stock values cannot be missing.")


# -----------------------------------------------------
# 5. Prepare store sales history
# -----------------------------------------------------

store_data = df[df["store"] == store_id].copy()

if store_data.empty:
    raise ValueError("Selected store was not found.")

latest_date = store_data["date"].max()

print("Latest Historical Date:", latest_date.date())


# -----------------------------------------------------
# 6. Forecast demand for every product
# -----------------------------------------------------

restock_results = []

for _, inventory_row in inventory.iterrows():

    item_id = int(inventory_row["item"])

    current_stock = float(inventory_row["current_stock"])

    # Get selected product history
    product_data = store_data[
        store_data["item"] == item_id
    ].sort_values("date")

    if len(product_data) < 14:
        print("Skipping product:", item_id,
              "- insufficient historical data")
        continue

    # Historical sales
    sales_history = product_data["sales"].tolist()

    # Store predictions during supplier lead time
    daily_forecasts = []

    # ---------------------------------------------
    # Recursive demand forecasting
    # ---------------------------------------------

    for day_number in range(1, lead_time_days + 1):

        forecast_date = latest_date + pd.Timedelta(
            days=day_number
        )

        # Date features
        year = forecast_date.year
        month = forecast_date.month
        day = forecast_date.day
        day_of_week = forecast_date.dayofweek

        # Lag features
        lag_1 = sales_history[-1]
        lag_7 = sales_history[-7]
        lag_14 = sales_history[-14]

        # Rolling features
        rolling_mean_7 = np.mean(sales_history[-7:])
        rolling_mean_14 = np.mean(sales_history[-14:])

        # Create model input
        input_data = pd.DataFrame([{
            "store": store_id,
            "item": item_id,
            "year": year,
            "month": month,
            "day": day,
            "day_of_week": day_of_week,
            "lag_1": lag_1,
            "lag_7": lag_7,
            "lag_14": lag_14,
            "rolling_mean_7": rolling_mean_7,
            "rolling_mean_14": rolling_mean_14
        }])

        input_data = input_data[features]

        # Predict demand
        prediction = model.predict(input_data)[0]

        prediction = max(0, prediction)

        daily_forecasts.append(prediction)

        # Add prediction to history
        sales_history.append(prediction)

    # ---------------------------------------------
    # Calculate inventory requirements
    # ---------------------------------------------

    expected_demand = sum(daily_forecasts)

    average_daily_demand = np.mean(daily_forecasts)

    # Initial safety stock assumption:
    # Half a day's average predicted demand
    safety_stock = average_daily_demand * 0.5

    required_stock = expected_demand + safety_stock

    recommended_order = max(
        0,
        required_stock - current_stock
    )

    recommended_order = int(np.ceil(recommended_order))

    # ---------------------------------------------
    # Determine stockout risk
    # ---------------------------------------------

    if current_stock < expected_demand:

        risk_status = "HIGH RISK"

    elif current_stock < required_stock:

        risk_status = "MEDIUM RISK"

    else:

        risk_status = "LOW RISK"

    # ---------------------------------------------
    # Save product result
    # ---------------------------------------------

    restock_results.append({

        "Store": store_id,

        "Product": item_id,

        "Current Stock": current_stock,

        "Expected Demand": round(expected_demand, 2),

        "Safety Stock": round(safety_stock, 2),

        "Required Stock": round(required_stock, 2),

        "Risk Status": risk_status,

        "Recommended Order": recommended_order

    })


# -----------------------------------------------------
# 7. Create final restock report
# -----------------------------------------------------

restock_df = pd.DataFrame(restock_results)

if restock_df.empty:
    raise ValueError("No products were available for analysis.")

# Sort products by risk and recommended order
risk_order = {
    "HIGH RISK": 0,
    "MEDIUM RISK": 1,
    "LOW RISK": 2
}

restock_df["Risk Priority"] = (
    restock_df["Risk Status"].map(risk_order)
)

restock_df = restock_df.sort_values(
    by=["Risk Priority", "Recommended Order"],
    ascending=[True, False]
).drop(columns=["Risk Priority"])

restock_df = restock_df.reset_index(drop=True)


# -----------------------------------------------------
# 8. Display complete restock report
# -----------------------------------------------------

print("\n==============================================")
print(" AUTOMATIC RESTOCK RECOMMENDATION REPORT")
print("==============================================")

display(restock_df)


# -----------------------------------------------------
# 9. Count risk categories
# -----------------------------------------------------

risk_summary = restock_df["Risk Status"].value_counts()

print("\n================================")
print("STOCKOUT RISK SUMMARY")
print("================================")

print("High Risk Products:",
      risk_summary.get("HIGH RISK", 0))

print("Medium Risk Products:",
      risk_summary.get("MEDIUM RISK", 0))

print("Low Risk Products:",
      risk_summary.get("LOW RISK", 0))


# -----------------------------------------------------
# 10. Calculate total recommended order
# -----------------------------------------------------

total_order = restock_df["Recommended Order"].sum()

print("\nTotal Products Analyzed:", len(restock_df))

print("Total Units Recommended for Ordering:",
      total_order)


# -----------------------------------------------------
# 11. Show only products requiring restocking
# -----------------------------------------------------

restock_required = restock_df[
    restock_df["Recommended Order"] > 0
]

print("\n================================")
print("PRODUCTS REQUIRING RESTOCKING")
print("================================")

display(restock_required)


# -----------------------------------------------------
# 12. Save report
# -----------------------------------------------------

restock_df.to_csv(
    "../reports/automatic_restock_report.csv",
    index=False
)

print("\nRestock report saved successfully!")
print("../reports/automatic_restock_report.csv")


# %%


# %%



