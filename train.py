import pandas as pd

# Replace with your actual file path
df = pd.read_csv("dataset_with_condition.csv")

# Check the first few rows
print(df.head())


from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

# Features and target
X = df[['Temperature', 'Humidity', 'CO', 'NH3']]
y = df['Condition']  # 'Fresh' or 'Spoiled'

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Random Forest
clf = RandomForestClassifier(n_estimators=100, random_state=42)
clf.fit(X_train, y_train)

# Predictions
y_pred = clf.predict(X_test)

# Evaluation
print("Accuracy:", accuracy_score(y_test, y_pred))
print(classification_report(y_test, y_pred))


import joblib

# Save the model
joblib.dump(clf, "food_quality_model.pkl")

print("✅ Model saved as 'food_quality_model.pkl'")

# To load it back later
loaded_model = joblib.load("food_quality_model.pkl")

# Test loaded model
print("Loaded model accuracy:", loaded_model.score(X_test, y_test))

