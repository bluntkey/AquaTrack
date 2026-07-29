import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

print("Connecting to database...")
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password=os.environ.get("DB_PASSWORD"),
    database="aquatrack"
)
cursor = db.cursor(dictionary=True)

# Scientific average temperatures (Celsius) for auto-population
temp_guide = {
    'Coral Reef': 26.5,
    'Arctic Ocean': -1.5,
    'Deep Sea': 4.0,
    'Coastal Waters': 18.0,
    'Tropical Coasts': 25.0,
    'Kelp Forest': 12.0
}

# 1. Extract existing habitats from the species table
cursor.execute("SELECT DISTINCT habitat FROM species WHERE habitat IS NOT NULL")
existing_habitats = cursor.fetchall()

for row in existing_habitats:
    habitat_text = row['habitat']
    # Match the temperature from the guide, default to 15.0 if unlisted
    temp = temp_guide.get(habitat_text, 15.0) 
    
    cursor.execute("""
        INSERT IGNORE INTO habitats (habitat_name, avg_water_temp_c) 
        VALUES (%s, %s)
    """, (habitat_text, temp))

db.commit()

# 2. Link the new habitat IDs back to the species table
cursor.execute("""
    UPDATE species s 
    JOIN habitats h ON s.habitat = h.habitat_name 
    SET s.habitat_id = h.id
""")
db.commit()

db.close()
print("Success! Habitats populated with temperatures and linked to species.")