import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
import pickle
import os

def generate_synthetic_data(samples=1000):
    """
    Generates synthetic traffic data.
    Traffic is generally higher during rush hours (8-10, 17-19)
    """
    np.random.seed(42)
    time_of_day = np.random.randint(0, 24, samples)
    
    # Previous traffic random between 0 and 10
    previous_traffic = np.random.uniform(0, 10, samples)
    
    predicted_traffic = []
    for hour, prev in zip(time_of_day, previous_traffic):
        # Base traffic influenced by previous
        base = prev * 0.5 
        
        # Rush hour multipliers
        if 8 <= hour <= 10 or 17 <= hour <= 19:
            base += np.random.uniform(3, 6)
        elif 0 <= hour <= 5: # Night time
            base += np.random.uniform(0, 1)
        else:
            base += np.random.uniform(1, 4)
            
        noise = np.random.normal(0, 1)
        # Clip between 0 and 10
        final_traffic = max(0, min(10, base + noise))
        predicted_traffic.append(final_traffic)
        
    return pd.DataFrame({
        'time_of_day': time_of_day,
        'previous_traffic': previous_traffic,
        'target_traffic': predicted_traffic
    })

def train_and_save_model():
    print("Generating synthetic data...")
    df = generate_synthetic_data(5000)
    
    X = df[['time_of_day', 'previous_traffic']]
    y = df['target_traffic']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("Training RandomForestRegressor...")
    model = RandomForestRegressor(n_estimators=100, max_depth=5, random_state=42)
    model.fit(X_train, y_train)
    
    preds = model.predict(X_test)
    mse = mean_squared_error(y_test, preds)
    print(f"Model trained. MSE: {mse:.4f}")
    
    # Save the model
    model_path = os.path.join(os.path.dirname(__file__), 'traffic_rf_model.pkl')
    with open(model_path, 'wb') as f:
        pickle.dump(model, f)
    print(f"Model saved to {model_path}")

class TrafficPredictor:
    def __init__(self):
        model_path = os.path.join(os.path.dirname(__file__), 'traffic_rf_model.pkl')
        if not os.path.exists(model_path):
            train_and_save_model()
            
        with open(model_path, 'rb') as f:
            self.model = pickle.load(f)
            
    def predict(self, time_of_day, previous_traffic):
        # sklearn expects a 2D array
        features = pd.DataFrame([{
            'time_of_day': time_of_day, 
            'previous_traffic': previous_traffic
        }])
        return float(self.model.predict(features)[0])

if __name__ == "__main__":
    train_and_save_model()
    
    # Quick test
    predictor = TrafficPredictor()
    print("Test Prediction (8 AM, High prev traffic 8):", predictor.predict(8, 8.0))
    print("Test Prediction (2 AM, Low prev traffic 2):", predictor.predict(2, 2.0))
