from flask import Flask, request, jsonify, render_template
import numpy as np
import joblib
import os

class FloodPredictionModel:
    _instance = None
    
    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            model_path = os.path.join(os.path.dirname(__file__), 'ml models', 'flood_prediction_model.pkl')
            cls._instance = joblib.load(model_path)
        return cls._instance

def predict_flood_risk(input_data):
    """
    Predict flood risk using the trained XGBoost model
    
    Args:
        input_data (dict): Dictionary containing input features
        
    Returns:
        dict: Prediction results including risk score, level, and recommendations
    """
    # Initialize model
    model = FloodPredictionModel.get_instance()
    
    # Define feature order expected by the model
    feature_order = [
        "MonsoonIntensity", "TopographyDrainage", "RiverManagement", 
        "Deforestation", "Urbanization", "ClimateChange", "DamsQuality", 
        "Siltation", "AgriculturalPractices", "Encroachments",
        "IneffectiveDisasterPreparedness", "DrainageSystems", 
        "CoastalVulnerability", "Landslides", "Watersheds", 
        "DeterioratingInfrastructure", "PopulationScore", "WetlandLoss",
        "InadequatePlanning", "PoliticalFactors"
    ]
    
    # Prepare input array in the correct order
    X = np.array([[input_data[feature] for feature in feature_order]])
    
    # Make prediction
    risk_score = float(model.predict(X)[0])
    
    # Determine risk level and recommendations
    if risk_score < 0.3:
        risk_level = "Low Risk"
        recommendations = [
            "Continue to monitor weather conditions",
            "Ensure drainage systems are clear of debris",
            "Review emergency plans as a precaution"
        ]
    elif risk_score < 0.7:
        risk_level = "Moderate Risk"
        recommendations = [
            "Monitor water levels closely",
            "Prepare emergency supplies",
            "Clear drainage systems and gutters",
            "Stay updated with local weather alerts"
        ]
    else:
        risk_level = "High Risk"
        recommendations = [
            "Activate emergency flood plans",
            "Prepare for possible evacuation",
            "Move valuables to higher ground",
            "Avoid crossing flooded areas",
            "Follow instructions from local authorities"
        ]
    
    return {
        "riskScore": risk_score,
        "riskLevel": risk_level,
        "riskDescription": f"The predicted flood probability is {risk_score*100:.1f}% - {risk_level}",
        "recommendations": recommendations
    }

# Initialize Flask app
app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        # Get data from request
        data = request.get_json()
        
        # Validate input data
        required_fields = [
            "MonsoonIntensity", "TopographyDrainage", "RiverManagement", 
            "Deforestation", "Urbanization", "ClimateChange", "DamsQuality", 
            "Siltation", "AgriculturalPractices", "Encroachments",
            "IneffectiveDisasterPreparedness", "DrainageSystems", 
            "CoastalVulnerability", "Landslides", "Watersheds", 
            "DeterioratingInfrastructure", "PopulationScore", "WetlandLoss",
            "InadequatePlanning", "PoliticalFactors"
        ]
        
        # Check if all required fields are present
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            return jsonify({
                'error': f'Missing required fields: {", ".join(missing_fields)}'
            }), 400
            
        # Validate field values (1-10)
        invalid_fields = []
        for field, value in data.items():
            if not isinstance(value, (int, float)) or value < 1 or value > 10:
                invalid_fields.append(f"{field} must be a number between 1 and 10")
                
        if invalid_fields:
            return jsonify({
                'error': 'Invalid input values',
                'details': invalid_fields
            }), 400
        
        # Make prediction
        result = predict_flood_risk(data)
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'error': 'An error occurred during prediction',
            'details': str(e)
        }), 500

# Example usage
if __name__ == "__main__":
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    
    # Run the Flask app
    app.run(debug=True, port=5001)
