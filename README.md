
# LendVigil AI - Loan Approval Classification

## Overview
LendVigil AI is an enterprise-grade machine learning application that leverages a Random Forest classifier to predict loan default probability and make automated approval decisions. The system processes applicant data and returns risk assessments in milliseconds.

## Features
- **AI-Powered Risk Assessment**: Random Forest model trained on historical loan data
- **Real-time Predictions**: Sub-second inference on loan applications
- **Interactive Web UI**: Modern, responsive frontend with risk visualization
- **MongoDB Integration**: Persistent storage of predictions and audit trails
- **Docker Support**: Production-ready containerization
- **REST API**: Seamless backend integration

## Tech Stack
- **Backend**: Flask, Python 3.14, Gunicorn
- **Frontend**: HTML5, Tailwind CSS, Chart.js
- **ML**: scikit-learn, joblib, pandas
- **Database**: MongoDB
- **Containerization**: Docker

## Project Structure
```
├── backend/              # Flask application
├── frontend/             # Web UI (HTML, CSS, JS)
├── inference/            # ML prediction module
├── model/                # Trained model artifacts
├── Dockerfile            # Production container config
├── requirements.txt      # Python dependencies
└── README.md             # This file
```

## Installation

### Local Setup
```bash
pip install -r requirements.txt
export MONGO_URI="your_mongodb_connection_string"
python -m backend.app
```

### Docker
```bash
docker build -t lendvigil-ai .
docker run -p 5000:5000 -e MONGO_URI="your_mongodb_uri" lendvigil-ai
```

## API Endpoints

### POST `/predict`
Predicts loan approval status.

**Request Body**:
```json
{
    "person_age": 30,
    "person_income": 85000,
    "person_emp_exp": 5,
    "person_home_ownership": "RENT",
    "loan_amnt": 15000,
    "loan_intent": "MEDICAL",
    "loan_percent_income": 0.18,
    "credit_score": 650,
    "previous_loan_defaults_on_file": "No"
}
```

**Response**:
```json
{
    "default_probability": 0.245,
    "loan_decision": "Approved",
    "threshold_used": 0.5
}
```

### GET `/health`
Health check endpoint.

## Model Details
- **Algorithm**: Random Forest Classifier
- **Features**: 11 (numeric + categorical with one-hot encoding)
- **Training Data**: `loan_data.csv` (10,000+ records)
- **Decision Threshold**: Configurable (default: 0.5)

## Input Validation
- **Numeric Fields**: age, income, employment experience, loan amount, DTI ratio, credit score
- **Categorical Fields**: home ownership (RENT/OWN/MORTGAGE/OTHER), loan intent (EDUCATION/MEDICAL/PERSONAL/VENTURE/HOMEIMPROVEMENT/DEBTCONSOLIDATION), previous defaults (Yes/No)

## Testing
```bash
python -m unittest inference.test_predictor
```

## Environment Variables
```
MONGO_URI=mongodb+srv://user:password@cluster.mongodb.net/?appName=db
```

## Development Notes
- The model threshold can be adjusted in `model/decision_threshold.pkl`
- All predictions are logged to MongoDB for monitoring and audit purposes
- The application gracefully handles MongoDB connection failures
