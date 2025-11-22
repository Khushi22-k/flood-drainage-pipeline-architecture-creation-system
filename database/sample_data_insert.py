import mysql.connector
from mysql.connector import Error

def insert_sample_data():
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password='1234',
            database='floodwatch'
        )
        cursor = connection.cursor()
        
        # Sample data without image_of_flood (NULL)
        sample_reports = [
            ('Downtown District', 40.712776, -74.005974, 8, 'Severe flooding in downtown area'),
            ('Riverside Park', 40.800676, -73.958335, 6, 'Water level rising near riverbank'),
            ('Green Valley', 39.854631, -105.027840, 3, 'Minor waterlogging in suburb'),
            ('Main Street', 41.403629, 2.174356, 9, 'Major road blocked due to flooding')
        ]
        
        insert_query = """
        INSERT INTO flood_reports (location_name, latitude, longitude, flood_level, description)
        VALUES (%s, %s, %s, %s, %s)
        """
        
        cursor.executemany(insert_query, sample_reports)
        connection.commit()
        print(f"{cursor.rowcount} sample flood reports inserted successfully.")
        
    except Error as e:
        print(f"Error inserting sample data: {e}")
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

if __name__ == '__main__':
    insert_sample_data()
