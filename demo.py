import pandas as pd
from sklearn.preprocessing import LabelEncoder, StandardScaler, PolynomialFeatures
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from xgboost import XGBClassifier
import joblib

# -----------------------------
# STEP 1: LOAD & CLEAN DATA
# -----------------------------
df = pd.read_csv("city_day.csv")

# Keep only needed columns
df = df[["City", "NH3", "CO", "AQI_Bucket"]]

# Drop missing values
df = df.dropna(subset=["NH3", "CO", "AQI_Bucket"]).reset_index(drop=True)

# Filter out invalid or extreme values
df = df[(df["NH3"] > 0) & (df["CO"] > 0)]
df = df[(df["NH3"] < 200) & (df["CO"] < 5)]

print("✅ Cleaned dataset shape:", df.shape)
print(df.head())

# -----------------------------
# STEP 2: SIMPLIFY AQI LABELS
# -----------------------------
def simplify_aqi(label):
    if label in ["Good", "Satisfactory", "Moderate"]:
        return "Good"
    else:
        return "Polluted"

df["Simplified_AQI"] = df["AQI_Bucket"].apply(simplify_aqi)

# -----------------------------
# STEP 3: FEATURE ENGINEERING
# -----------------------------
# Using NH3 and CO only
X = df[["NH3", "CO"]]
y = df["Simplified_AQI"]

# Optional: polynomial expansion for better accuracy
poly = PolynomialFeatures(degree=3, include_bias=False)
X_poly = poly.fit_transform(X)

# -----------------------------
# STEP 4: ENCODING & SCALING
# -----------------------------
encoder = LabelEncoder()
y_encoded = encoder.fit_transform(y)

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X_poly)

# -----------------------------
# STEP 5: TRAIN-TEST SPLIT
# -----------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y_encoded, test_size=0.2, random_state=42
)

# -----------------------------
# STEP 6: TRAIN MODEL
# -----------------------------
model = XGBClassifier(
    n_estimators=300,
    learning_rate=0.05,
    max_depth=5,
    subsample=0.8,
    colsample_bytree=0.8,
    random_state=42
)

model.fit(X_train, y_train)

# -----------------------------
# STEP 7: EVALUATE
# -----------------------------
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)

print(f"\n🎯 Model Accuracy: {accuracy:.4f}")

# -----------------------------
# STEP 8: SAVE MODEL & SCALER
# -----------------------------
joblib.dump(model, "aqi_model.pkl")
joblib.dump(scaler, "scaler.pkl")
joblib.dump(poly, "poly.pkl")
joblib.dump(encoder, "label_encoder.pkl")

print("\n✅ Model, scaler, and encoder saved successfully!")


