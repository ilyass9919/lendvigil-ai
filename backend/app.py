from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import sys
import os
import logging
from datetime import datetime
from dotenv import load_dotenv 
from pymongo import MongoClient 

load_dotenv() 

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from inference.predictor import predict_loan_default

app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# DATABASE CONNECTION
mongo_uri = os.getenv("MONGO_URI")
collection = None

if mongo_uri:
    try:
        client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
        db = client['loanguard_db']
        collection = db['applications']
        client.server_info()
        logging.info("Connected to MongoDB Successfully")
    except Exception as e:
        logging.warning(f"MongoDB Connection Failed: {e}. App will run without saving data.")
        collection = None
else:
    logging.warning("No MONGO_URI found in .env. App will run without saving data.")

# FRONTEND ROUTES

@app.route("/")
def serve_frontend():
    # Serves the index.html from the frontend folder
    return send_from_directory('../frontend', 'index.html')

@app.route("/<path:path>")
def serve_static(path):
    return send_from_directory('../frontend', path)

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "Loan Approval API is running"})

# API ROUTES

@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Invalid or empty JSON body"}), 400

        result = predict_loan_default(data)

        if "errors" in result:
            return jsonify(result), 400

        if collection is not None: 
            try:
                record = {
                    "input_data": data,
                    "prediction": result,
                    "timestamp": datetime.utcnow(),
                    "app_version": "1.0.0"
                }
                collection.insert_one(record)
                logging.info("Prediction saved to MongoDB")
            except Exception as db_error:
                logging.error(f"Failed to save to DB: {db_error}")

        return jsonify(result), 200

    except Exception as e:
        logging.error(f"Error: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)




