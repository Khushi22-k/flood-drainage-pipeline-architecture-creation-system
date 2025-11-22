import os
from dotenv import load_dotenv
from datetime import datetime
from openai import OpenAI
import requests

# Load environment variables and API key at import time for use in HTTP calls
load_dotenv()
API_KEY = os.getenv("OPENAI_API_KEY")


def setup_openai():
    """Load environment variables and initialize OpenAI client."""
    load_dotenv()  # Load environment variables from .env file
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("Please set your OPENAI_API_KEY in the .env file")
    return OpenAI(api_key=api_key)


def generate_image(prompt, model="dall-e-3", size="1024x1024", quality="standard", n=1):
    """
    Generate an image using OpenAI's DALL-E model.

    Args:
        prompt (str): Text description of the desired image
        model (str): DALL-E model version to use
        size (str): Size of the generated image
        quality (str): Quality setting ('standard' or 'hd')
        n (int): Number of images to generate (1 for DALL-E 3)

    Returns:
        str: URL of the generated image
    """
    try:
        client = setup_openai()
        response = client.images.generate(
            model=model,
            prompt=prompt,
            size=size,
            quality=quality,
            n=n
        )
        return response.data[0].url
    except Exception as e:
        print(f"Error generating image: {str(e)}")
        raise
def save_image_data(image_data, filename=None):
    """Save the image data to a file with a timestamp."""
    if not image_data:
        return
        
    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"generated_image_{timestamp}.txt"
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(f"Generated Image Data: {image_data}\n")
    print(f"Image data saved to {os.path.abspath(filename)}")

def input_prompt_structure():
    """Return the prompt template for pipeline design."""
    return """Generate a detailed technical drawing of a drainage system design based on these specifications:
    Project: {project_name}
    Location: {location_name}
    Area Radius: {radius_m} meters
    Flood Extent: {flood_extent_description}
    Pipeline Path: {pipeline_path}
    Manhole Locations: {manhole_locations}
    Discharge Point: {discharge_location}
    Design Parameters:
    - Return Period: {return_period_years} years
    - Maximum Pipe Diameter: {max_pipe_diameter_m} mm
    
    The drawing should be a professional engineering diagram showing:
    1. Aerial view of the pipeline layout
    2. Marked flood-affected areas
    3. Pipe sizes and slopes
    4. Manhole locations and connections
    5. Discharge point with flow direction
    6. Scale and north arrow
    """

def main():
    print("Flood Drainage System Image Generation Tool")
    print("-------------------------------------------")

    try:
        # Initialize OpenAI client
        client = setup_openai()

        # Get user input
        print("\nEnter the project details:")
        project_name = input("Project Name: ")
        location = input("Location: ")
        radius = input("Radius (meters): ")
        flood_extent = input("Flood Extent Description: ")
        pipeline_path = input("Pipeline Path: ")
        manhole_locations = input("Manhole Locations: ")
        discharge_location = input("Discharge Location: ")
        return_period = input("Return Period (years): ")
        max_pipe_diameter = input("Max Pipe Diameter (mm): ")

        # Generate the prompt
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

        # Generate image
        print("\nGenerating your image...")
        image_data = generate_image(prompt)

        if image_data:
            print("\nImage generated successfully!")
            print("\nImage URL:")
            print(image_data)

            # Save the image data
    except Exception as e:
        return f"Error generating report: {e}"
    save_image_data(image_data)
if __name__ == "__main__":
    main()