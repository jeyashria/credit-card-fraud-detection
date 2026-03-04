import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest
from xgboost import XGBClassifier
from imblearn.over_sampling import SMOTE
import joblib

# Load dataset
df = pd.read_csv("../data/creditcard.csv")

X = df.drop("Class", axis=1)
y = df["Class"]

# Scale
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# SMOTE
smote = SMOTE(random_state=42)
X_resampled, y_resampled = smote.fit_resample(X_scaled, y)

# Stage 1 - Anomaly Detection
iso_model = IsolationForest(contamination=0.01, random_state=42)
iso_model.fit(X_resampled)

# Stage 2 - Classification
clf_model = XGBClassifier(use_label_encoder=False, eval_metric='logloss')
clf_model.fit(X_resampled, y_resampled)

# Save models
joblib.dump(iso_model, "iso_model.pkl")
joblib.dump(clf_model, "clf_model.pkl")
joblib.dump(scaler, "scaler.pkl")

print("✅ Models trained and saved successfully!")