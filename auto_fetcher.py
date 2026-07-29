import requests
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

# 1. Auto-Populate Users
cursor.execute("INSERT IGNORE INTO users (username) VALUES ('GBIF API'), ('Anonymous Explorer')")
db.commit()
cursor.execute("UPDATE sightings SET user_id = (SELECT id FROM users WHERE username = 'GBIF API') WHERE user_id IS NULL")
db.commit()

# 2. Auto-Populate Conservation Statuses from existing data
cursor.execute("SELECT DISTINCT endangered_status FROM species WHERE endangered_status IS NOT NULL")
for row in cursor.fetchall():
    cursor.execute("INSERT IGNORE INTO conservation_statuses (status_name) VALUES (%s)", (row['endangered_status'],))
db.commit()

# Link the statuses to the species table
cursor.execute("""
    UPDATE species s 
    JOIN conservation_statuses cs ON s.endangered_status = cs.status_name 
    SET s.status_id = cs.id
""")
db.commit()

# 3. Auto-Fetch Marine Sanctuaries from GBIF API
print("Fetching Research Institutions from GBIF API...")
cursor.execute("SELECT id, scientific_name FROM species")
species_list = cursor.fetchall()

for sp in species_list:
    url = f"https://api.gbif.org/v1/occurrence/search?scientificName={sp['scientific_name']}&limit=1"
    response = requests.get(url).json()
    
    institution = 'Global Marine Database' # Default fallback
    if 'results' in response and len(response['results']) > 0:
        institution = response['results'][0].get('institutionCode', 'Global Marine Database')
        if not institution: 
            institution = 'Global Marine Database'
            
    cursor.execute("INSERT IGNORE INTO marine_sanctuaries (name) VALUES (%s)", (institution,))
    cursor.execute("SELECT id FROM marine_sanctuaries WHERE name = %s", (institution,))
    sanc_id = cursor.fetchone()['id']
    cursor.execute("UPDATE species SET sanctuary_id = %s WHERE id = %s", (sanc_id, sp['id']))

db.commit()
db.close()
print("Success! All tables populated and integrated.")