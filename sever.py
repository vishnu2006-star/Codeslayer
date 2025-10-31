# server.py
from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib

app = Flask(__name__)
CORS(app)  # Allow React frontend to access

model = joblib.load("food_quality_model.pkl")

@app.route('/predict', methods=['POST'])
def predict():
    data = request.get_json()
    try:
        features = [[
            float(data['Temperature']),
            float(data['Humidity']),
            float(data['CO']),
            float(data['NH3'])
        ]]
        prediction = model.predict(features)[0]
        return jsonify({'prediction': prediction})
    except Exception as e:
        return jsonify({'error': str(e)})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

