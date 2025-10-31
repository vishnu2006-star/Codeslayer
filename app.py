from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib

app = Flask(__name__)
CORS(app)

# Load trained ML model
model = joblib.load("food_quality_model.pkl")

# Store latest ESP32 reading
latest_data = {}

@app.route("/data", methods=["POST"])
def receive_data():
    global latest_data
    data = request.get_json()

    # Example expected data
    # {"Temperature": 28.5, "Humidity": 70, "MQ135(CO)": 35.4, "MQ135(NH3)": 45.2}

    features = [[data["Temperature"], data["Humidity"], data["CO"], data["NH3"]]]
    prediction = model.predict(features)[0]

    latest_data = {
        "Temperature": data["Temperature"],
        "Humidity": data["Humidity"],
        "MQ135(CO)": data["CO"],
        "MQ135(NH3)": data["NH3"],
        "Prediction": prediction
    }
    return jsonify({"message": "Data received", "prediction": prediction})

@app.route("/latest", methods=["GET"])
def get_latest():
    if latest_data:
        return jsonify(latest_data)
    return jsonify({"error": "No data yet"}), 404

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)


