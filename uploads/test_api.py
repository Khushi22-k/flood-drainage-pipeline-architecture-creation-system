import requests

url = "http://localhost:5000/generate-pipeline"

data = {
    "projectName": "Test Project",
    "location": "Test Location",
    "radius": "1500",
    "pipelinePath": "Test Path",
    "floodExtent": "Test Extent",
    "manholeLocations": "Test Locations",
    "dischargeLocation": "Test Discharge",
    "returnPeriod": "25",
    "maxPipeDiameter": "800"
}

response = requests.post(url, json=data)
print("Status Code:", response.status_code)
print("Response:", response.json())
