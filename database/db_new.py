import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv

load_dotenv()

# Database configuration (you can move these to .env for security)
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_USER = os.getenv('DB_USER', 'root')
DB_PASSWORD = os.getenv('DB_PASSWORD', '1234')
DB_NAME = os.getenv('DB_NAME', 'floodwatch')

def get_db_connection():
    """Establish a connection to the MySQL database."""
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password=1234,
            database='floodwatch'
        )
        if connection.is_connected():
            return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

def initialize_database():
    """Create the database and table if they don't exist."""
    try:
        # Connect without specifying database to create it if needed
        connection = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD
        )
        cursor = connection.cursor()

        # Create database if it doesn't exist
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
        cursor.execute(f"USE {DB_NAME}")

        # Create flood_reports table with specified columns
        create_table_query = """
        CREATE TABLE IF NOT EXISTS flood_reports (
            id INT AUTO_INCREMENT PRIMARY KEY,
            image_of_flood BLOB(255),
            location_name VARCHAR(255) NOT NULL,
            latitude DECIMAL(10, 6),
            longitude DECIMAL(10, 6),
            flood_level INT NOT NULL CHECK (flood_level BETWEEN 1 AND 10),
            description TEXT NOT NULL,
            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        cursor.execute(create_table_query)
        connection.commit()
        print("Database and table initialized successfully.")

    except Error as e:
        print(f"Error initializing database: {e}")
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

def insert_report(location_name, description, flood_level, image_of_flood=None, latitude=None, longitude=None):
    """Insert a new flood report into the database.

    Signature matches `app.py` call: `(location, description, flood_level, image_filename)`.
    `image_of_flood` stores the filename of the uploaded image (or `None`).
    Latitude and longitude are optional and will be stored as NULL when not provided.
    """
    connection = get_db_connection()
    if not connection:
        return None

    try:
        cursor = connection.cursor()
        insert_query = """
        INSERT INTO flood_reports (image_of_flood, location_name, latitude, longitude, flood_level, description)
        VALUES (%s, %s, %s, %s, %s, %s)
        """
        cursor.execute(insert_query, (image_of_flood, location_name, latitude, longitude, flood_level, description))
        connection.commit()
        report_id = cursor.lastrowid
        return report_id
    except Error as e:
        print(f"Error inserting report: {e}")
        return None
    finally:
        if connection and connection.is_connected():
            cursor.close()
            connection.close()

def fetch_data():
    """Fetch all flood reports from the database."""  
    connection = get_db_connection()
    if not connection:
        return []

    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT location_name, latitude, longitude, flood_level, description, submitted_at FROM flood_reports ORDER BY submitted_at DESC")
        reports = cursor.fetchall()
        # Debug print to check types of image_of_flood field
        return reports
    except Error as e:
        print(f"Error fetching reports: {e}")
        return []
    finally:
        if connection and connection.is_connected():
            cursor.close()
            connection.close()
