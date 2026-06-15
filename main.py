from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine
import pandas as pd
import joblib
from datetime import datetime

# =====================================================
# APP
# =====================================================
app = FastAPI(
    title="Medication Demand Prediction API",
    version="1.0"
)

# =====================================================
# DB CONNECTION
# =====================================================
DB_USER = "root"
DB_PASSWORD = ""
DB_HOST = "localhost"
DB_NAME = "pharmacy_db"

engine = create_engine(
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"
)

# =====================================================
# MODEL
# =====================================================
model = joblib.load("model/model.pkl")

# =====================================================
# INPUT
# =====================================================
class MedicationRequest(BaseModel):
    medication_id: int

# =====================================================
# HOME
# =====================================================
@app.get("/")
def home():
    return {
        "status": "online",
        "message": "Medication Prediction API",
        "documentation": "/docs"
    }

# =====================================================
# MEDICATIONS (FIX IMPORTANT)
# =====================================================
@app.get("/medications")
def get_medications():
    try:
        df = pd.read_sql(
            "SELECT id, name FROM medications",
            engine
        )

        return df.to_dict(orient="records")

    except Exception as e:
        return {"detail": str(e)}
# =====================================================
# FEATURES
# =====================================================
def calculate_features(medication_id):

    query = f"""
    SELECT sale_date, quantity_sold
    FROM sales
    WHERE medication_id = {medication_id}
    ORDER BY sale_date
    """

    df = pd.read_sql(query, engine)

    if df.empty:
        return None

    df["sale_date"] = pd.to_datetime(df["sale_date"])

    rolling_7 = df["quantity_sold"].tail(7).mean()
    rolling_30 = df["quantity_sold"].tail(30).mean()

    today = datetime.now()

    return {
        "rolling_7": rolling_7,
        "rolling_30": rolling_30,
        "day_of_week": today.weekday(),
        "month": today.month
    }

# =====================================================
# PREDICT
# =====================================================
@app.post("/predict")
def predict(data: MedicationRequest):

    features = calculate_features(data.medication_id)

    if features is None:
        raise HTTPException(404, "No sales data")

    X = [[
        features["rolling_7"],
        features["rolling_30"],
        features["day_of_week"],
        features["month"]
    ]]

    prediction = model.predict(X)[0]

    return {
        "medication_id": data.medication_id,
        "rolling_7": round(float(features["rolling_7"]), 2),
        "rolling_30": round(float(features["rolling_30"]), 2),
        "predicted_demand": round(float(prediction), 2)
    }

# =====================================================
# RECOMMENDATION
# =====================================================
@app.post("/recommend")
def recommend(data: MedicationRequest):

    features = calculate_features(data.medication_id)

    if features is None:
        raise HTTPException(404, "No sales data")

    X = [[
        features["rolling_7"],
        features["rolling_30"],
        features["day_of_week"],
        features["month"]
    ]]

    prediction = model.predict(X)[0]

    # STOCK
    stock_df = pd.read_sql(
        f"SELECT current_stock FROM stock_movements WHERE medication_id={data.medication_id}",
        engine
    )

    if stock_df.empty:
        raise HTTPException(404, "Stock not found")

    current_stock = stock_df.iloc[0]["current_stock"]

    # MEDICATION INFO
    med_df = pd.read_sql(
        f"SELECT name, min_stock_level FROM medications WHERE id={data.medication_id}",
        engine
    )

    if med_df.empty:
        raise HTTPException(404, "Medication not found")

    name = med_df.iloc[0]["name"]
    min_stock = med_df.iloc[0]["min_stock_level"]

    remaining = current_stock - prediction

    if remaining <= min_stock:
        status = "CRITIQUE"
        priority = "HAUTE"
    elif remaining <= min_stock * 1.3:
        status = "ATTENTION"
        priority = "MOYENNE"
    else:
        status = "OK"
        priority = "BASSE"

    return {
        "medication_id": data.medication_id,
        "medication_name": name,
        "predicted_demand": round(float(prediction), 2),
        "current_stock": int(current_stock),
        "min_stock_level": int(min_stock),
        "estimated_remaining_stock": round(float(remaining), 2),
        "priority_level": priority,
        "recommendation_status": status
    }