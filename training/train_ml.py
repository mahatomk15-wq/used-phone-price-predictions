import pandas as pd
import numpy as np
import pickle
import os

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score

# Load dataset
df = pd.read_excel("data/used_phone-1.csv.xlsx")

print("Dataset Loaded")
print(df.head())

# Encode categorical features
le_brand = LabelEncoder()
le_model = LabelEncoder()
le_condition = LabelEncoder()

df["brand"] = le_brand.fit_transform(df["brand"])
df["model"] = le_model.fit_transform(df["model"])
df["condition"] = le_condition.fit_transform(df["condition"])

# Features & target
X = df.drop(columns="resale_price")
y = df["resale_price"]

# Train test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Scale features
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

# Train model
model = RandomForestRegressor(n_estimators=200)
model.fit(X_train, y_train)

# Evaluate
pred = model.predict(X_test)

print("Model Accuracy:", r2_score(y_test, pred))

# Save models
os.makedirs("models", exist_ok=True)

pickle.dump(model, open("models/used_phone.pkl","wb"))
pickle.dump(scaler, open("models/scaler.pkl","wb"))

pickle.dump(le_brand, open("models/le_brand.pkl","wb"))
pickle.dump(le_model, open("models/le_model.pkl","wb"))
pickle.dump(le_condition, open("models/le_condition.pkl","wb"))

print("Models Saved Successfully")