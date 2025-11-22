import requests
import json

# Test data for pipeline design
test_data = {
    "projectName": "Test Flood Drainage Project",
    "location": "Mumbai, India",
    "radius": "1500",
    "pipelinePath": "Main drainage route along River A",
    "floodExtent": "500m radius affected area",
    "manholeLocations": "Every 50m intervals",
    "dischargeLocation": "River outlet point",
    "returnPeriod": "25",
    "maxPipeDiameter": "800"
}

def test_pipeline_generation():
    try:
        # Send POST request to the generate-pipeline endpoint
        response = requests.post(
            'http://localhost:5000/generate-pipeline',
            json=test_data,
            headers={'Content-Type': 'application/json'},
            timeout=30
        )

        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")

        if response.status_code == 200:
            result = response.json()
            print("Success:", result.get('success'))
            if result.get('success'):
                print("Response HTML length:", len(result.get('response', '')))
                # Check if image URL is present in response
                response_html = result.get('response', '')
                if 'img src=' in response_html:
                    print("Image URL found in response")
                else:
                    print("No image URL found in response")
                print("First 500 chars of response:", response_html[:500])
            else:
                print("Error:", result.get('error'))
        else:
            print("Error response:", response.text)

    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")

if __name__ == "__main__":
    test_pipeline_generation()
