import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import joblib
import os

# Define paths
DATA_PATH = os.path.join("data", "accident.csv")
MODEL_DIR = "models"
MODEL_PATH = os.path.join(MODEL_DIR, "accident_predictor.pkl")
ENCODER_PATH = os.path.join(MODEL_DIR, "label_encoders.pkl")

def train_model():
    print("⏳ Loading data...")
    if not os.path.exists(DATA_PATH):
        print(f"❌ Error: Data file not found at {DATA_PATH}")
        return

    df = pd.read_csv(DATA_PATH)
    
    # Select relevant features for prediction
    features = [
        'Weather Conditions', 
        'Road Type', 
        'Road Condition', 
        'Lighting Conditions', 
        'Speed Limit (km/h)', 
        'Alcohol Involvement'
    ]
    target = 'Accident Severity'
    
    # Filter and clean data
    df = df[features + [target]].dropna()
    
    # Encode categorical variables
    encoders = {}
    for col in ['Weather Conditions', 'Road Type', 'Road Condition', 'Lighting Conditions', 'Alcohol Involvement', 'Accident Severity']:
        le = LabelEncoder()
        df[col] = le.fit_transform(df[col])
        encoders[col] = le
    
    X = df[features]
    y = df[target]
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Train model
    print("🧠 Training Random Forest Classifier...")
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    # Evaluate
    accuracy = model.score(X_test, y_test)
    print(f"✅ Model trained! Accuracy: {accuracy:.2%}")
    
    # Save model and encoders
    if not os.path.exists(MODEL_DIR):
        os.makedirs(MODEL_DIR)
        
    joblib.dump(model, MODEL_PATH)
    joblib.dump(encoders, ENCODER_PATH)
    print(f"💾 Model saved to {MODEL_PATH}")
    print(f"💾 Encoders saved to {ENCODER_PATH}")

if __name__ == "__main__":
    train_model()
