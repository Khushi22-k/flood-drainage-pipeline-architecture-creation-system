from flask import Flask, request, jsonify, send_from_directory, url_for
from flask_cors import CORS
import os
import sys
import requests
from pathlib import Path
import joblib
from genmodel.gen_model import setup_openai, generate_image, input_prompt_structure
import os
from dotenv import load_dotenv
from database.db_new import initialize_database, insert_report, fetch_data
import uuid

load_dotenv()  # loads .env into environment

API_KEY = os.getenv("OPENAI_API_KEY")
print("API KEY LOADED:", API_KEY)

# Add the gen ai model directory to the path
sys.path.append(str(Path(__file__).parent / 'gen ai model'))

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Create uploads directory if it doesn't exist
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Store generated image URLs
image_urls = {}
# Load the ML model
MODEL_PATH = os.path.join('ml models', 'flood_model.joblib')
try:
    flood_model = joblib.load(MODEL_PATH)
    print("ML model loaded successfully")
except Exception as e:
    print(f"Error loading ML model: {e}")
    flood_model = None

def setup_openai():
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("Please set your OPENAI_API_KEY in the .env file")


@app.route('/predict', methods=['POST'])
def predict_flood_risk():
    if not flood_model:
        return jsonify({'error': 'Prediction model not available'}), 500
    
    try:
        # Get form data
        data = request.get_json()
        
        # Extract features in the correct order expected by the model
        features = [
            data.get('MonsoonIntensity', 5),
            data.get('TopographyDrainage', 5),
            data.get('RiverManagement', 5),
            data.get('Deforestation', 5),
            data.get('Urbanization', 5),
            data.get('ClimateChange', 5),
            data.get('DamsQuality', 5),
            data.get('Siltation', 5),
            data.get('AgriculturalPractices', 5),
            data.get('Encroachments', 5),
            data.get('IneffectiveDisasterPreparedness', 5),
            data.get('DrainageSystems', 5),
            data.get('CoastalVulnerability', 5),
            data.get('Landslides', 5),
            data.get('Watersheds', 5),
            data.get('DeterioratingInfrastructure', 5),
            data.get('PopulationScore', 5),
            data.get('WetlandLoss', 5),
            data.get('InadequatePlanning', 5),
            data.get('PoliticalFactors', 5)
        ]
        
        # Make prediction
        probability = flood_model.predict([features])[0]  # Get predicted flood probability
        risk_level = "High" if probability >= 0.7 else "Medium" if probability >= 0.4 else "Low"
        
        return jsonify({
            'success': True,
            'probability': float(probability),
            'risk_level': risk_level,
            'risk_percentage': round(probability * 100, 2)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/generate-pipeline', methods=['POST'])
def generate_pipeline():
    try:
        # Get JSON data from request
        data = request.get_json()
        if not data:
            return jsonify({'error': "No data provided"})
        
        # Extract form data
        project_name = data.get('projectName', '')
        location = data.get('location', '')
        radius = data.get('radius', '1500')
        pipeline_path = data.get('pipelinePath', '')
        flood_extent = data.get('floodExtent', '')
        manhole_locations = data.get('manholeLocations', '')
        discharge_location = data.get('dischargeLocation', '')
        return_period = data.get('returnPeriod', '25')
        max_pipe_diameter = data.get('maxPipeDiameter', '800')
        
        # Generate the prompt using the input prompt structure
        prompt_template = input_prompt_structure()
        prompt = prompt_template.format(
            project_name=project_name,
            location_name=location,
            radius_m=radius,
            flood_extent_description=flood_extent,
            pipeline_path=pipeline_path,
            manhole_locations=manhole_locations,
            discharge_location=discharge_location,
            return_period_years=return_period,
            max_pipe_diameter_m=max_pipe_diameter
        )
        
        try:
            # Generate image using Gemini
            resp = requests.post(
    "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateImage",
    headers={"x-goog-api-key": API_KEY},
    json={ "prompt":prompt }
)

            image_url = generate_image(prompt)
            
            if not image_url:
                raise Exception("Failed to generate image")
                
            # Store the image URL with a unique ID
            import uuid
            image_id = str(uuid.uuid4())
            image_urls[image_id] = image_url
            
            # Create the response with the image
            response_html = f"""
            <div class="alert alert-success">
                <h4>Pipeline Design Generated Successfully</h4>
                <div class="row">
                    <div class="col-md-6">
                        <p><strong>Project Name:</strong> {project_name}</p>
                        <p><strong>Location:</strong> {location}</p>
                        <p><strong>Radius:</strong> {radius} meters</p>
                        <p><strong>Return Period:</strong> {return_period} years</p>
                        <p><strong>Max Pipe Diameter:</strong> {max_pipe_diameter} mm</p>
                    </div>
                    <div class="col-md-6">
                        <h5>Design Recommendations:</h5>
                        <ul>
                            <li>Recommended pipe material: HDPE (High-Density Polyethylene)</li>
                            <li>Optimal slope: 0.5% to 2% gradient</li>
                            <li>Suggested number of manholes: {int(int(radius)/50)}</li>
                            <li>Estimated project duration: {int(int(radius)/100) + 2} weeks</li>
                        </ul>
                    </div>
                </div>
                <div class="mt-4">
                    <h4>Generated Pipeline Design</h4>
                    <div class="text-center my-4">
                        <img src="{image_url}" alt="Generated Pipeline Design" class="img-fluid rounded shadow" style="max-width: 100%; height: auto;">
                        <div class="mt-2">
                            <a href="{image_url}" class="btn btn-primary btn-sm" download="pipeline-design-{project_name}.png">
                                <i class="fas fa-download me-1"></i> Download Image
                            </a>
                        </div>
                    </div>
                </div>
            </div>
            """
            
            return jsonify({
                "success": True,
                "response": response_html
            })
            
        except Exception as e:
            return jsonify({
                "success": False,
                "error": f"Error generating image: {str(e)}"
            }), 500
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"An error occurred: {str(e)}"
        }), 500

# Add this route to serve the main HTML file
@app.route('/')
def serve_index():
    return send_from_directory('frontend', 'floodwatch.html')

# Add this route to serve other static files (CSS, JS, etc.)
@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('frontend', path)

@app.route('/api/reports', methods=['GET'])
def get_reports():
    try:
        reports = fetch_data()
        # Exclude image_of_flood field entirely to prevent serialization issues
        processed_reports = []
        for r in reports:
            r_copy = r.copy()
            if 'image_of_flood' in r_copy:
                del r_copy['image_of_flood']
            processed_reports.append(r_copy)
        return jsonify({'success': True, 'reports': processed_reports})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/reports/high-risk', methods=['GET'])
def get_high_risk_reports():
    try:
        reports = fetch_data()
        high_risk_reports = [report for report in reports if report['flood_level'] > 4]
        processed_reports = []
        for r in high_risk_reports:
            r_copy = r.copy()
            if 'image_of_flood' in r_copy:
                del r_copy['image_of_flood']
            processed_reports.append(r_copy)
        return jsonify({'success': True, 'reports': processed_reports})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# Add submit-report route to handle flood report submissions with file upload
@app.route('/submit-report', methods=['POST'])
def submit_report():
    try:
        # Get data from request
        location = request.form.get('location')
        description = request.form.get('description')
        flood_level = int(request.form.get('flood_level', 0))
        image_file = request.files.get('image')

        if not location or not description:
            return jsonify({'success': False, 'error': 'Missing required fields'}), 400

        image_filename = None
        if image_file:
            image_filename = str(uuid.uuid4()) + "_" + image_file.filename
            image_path = os.path.join(UPLOAD_FOLDER, image_filename)
            image_file.save(image_path)

        # Insert report into database
        insert_report(location, description, flood_level, image_filename)
        return jsonify({'success': True, 'message': 'Report submitted successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


if __name__ == '__main__':
    # Ensure the upload directory exists
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    # Initialize database
    initialize_database()
    
    # Run the app
    app.run(debug=True, port=5000)
