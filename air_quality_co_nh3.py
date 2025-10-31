import pandas as pd

# Load your dataset (make sure city_day.csv is in the same folder)
df = pd.read_csv("city_day.csv")

# Show the first few rows
print(df.head())

# Keep only relevant columns
df = df[["City", "NH3", "CO", "AQI_Bucket"]]

# Drop missing values
df = df.dropna(subset=["NH3", "CO", "AQI_Bucket"])

# Reset index
df.reset_index(drop=True, inplace=True)

print("Cleaned dataset shape:", df.shape)
print(df.head())

from sklearn.preprocessing import LabelEncoder

encoder = LabelEncoder()
df["AQI_Label"] = encoder.fit_transform(df["AQI_Bucket"])

print(df[["AQI_Bucket", "AQI_Label"]].head())

df = df.dropna(subset=["NH3", "CO", "AQI_Bucket"])
df = df[(df["NH3"] > 0) & (df["CO"] > 0)]
df = df[(df["NH3"] < 200) & (df["CO"] < 5)]


def simplify_aqi(label):
    if label in ["Good", "Satisfactory", "Moderate"]:
        return "Good"
    else:
        return "Polluted"

df["Simplified_AQI"] = df["AQI_Bucket"].apply(simplify_aqi)


from sklearn.preprocessing import PolynomialFeatures

poly = PolynomialFeatures(degree=3, include_bias=False)
X_poly = poly.fit_transform(df[["NH3", "CO"]])


from xgboost import XGBClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

# Encode
encoder = LabelEncoder()
df["AQI_Label"] = encoder.fit_transform(df["Simplified_AQI"])

# Scale
scaler = StandardScaler()
X_scaled = scaler.fit_transform(df[["NH3", "CO"]])
y = df["AQI_Label"]



# Split
X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)

# Train
model = XGBClassifier(n_estimators=200, learning_rate=0.1, max_depth=4)
model.fit(X_train, y_train)

# Evaluate
y_pred = model.predict(X_test)
print("✅ Accuracy:", accuracy_score(y_test, y_pred))


