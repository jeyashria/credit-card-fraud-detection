import joblib
import numpy as np

iso_model = joblib.load("iso_model.pkl")
clf_model = joblib.load("clf_model.pkl")
scaler = joblib.load("scaler.pkl")

def hybrid_predict(data):

    data_scaled = scaler.transform([data])

    anomaly = iso_model.predict(data_scaled)

    fraud_prob = clf_model.predict_proba(data_scaled)[0][1]
    risk_score = int(fraud_prob * 100)

    if anomaly == -1 and fraud_prob > 0.7:
        status = "High Risk Fraud"
    elif fraud_prob > 0.4:
        status = "Medium Risk"
    else:
        status = "Low Risk"

    return status, risk_score