import requests
import mysql.connector
from datetime import datetime

# Connect to AquaTrack database
print("Connecting to database...")
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password=os.environ.get("DB_PASSWORD"),
    database="aquatrack"
)
cursor = db.cursor(dictionary=True)

# Get only animals that are missing from the map
query = """
    SELECT id, scientific_name 
    FROM species 
    WHERE id NOT IN (SELECT DISTINCT species_id FROM sightings)
"""
cursor.execute(query)
missing_animals = cursor.fetchall()

if not missing_animals:
    print("Great news! Every single animal in your database already has sightings mapped.")
    exit()

print(f"Successfully connected! Found {len(missing_animals)} species missing from the map. Starting data collection...\n")
total_sightings_added = 0

# Loop through the missing animals
for animal in missing_animals:
    species_id = animal['id']
    raw_name = animal['scientific_name']
    
    if not raw_name:
        continue
        
    name_parts = raw_name.strip().split()
    if len(name_parts) >= 2:
        name_parts[0] = name_parts[0].capitalize()
        for i in range(1, len(name_parts)):
            name_parts[i] = name_parts[i].lower()
        search_name = " ".join(name_parts)
    elif len(name_parts) == 1:
        search_name = name_parts[0].capitalize()
    else:
        search_name = raw_name

    print(f"Asking GBIF for sightings of: {search_name}...")

    # GBIF API fetching 5 coordinates
    url = f"https://api.gbif.org/v1/occurrence/search?scientificName={search_name}&limit=5&hasCoordinate=true"
    
    try:
        response = requests.get(url)
        data = response.json() 
        
        sightings_added = 0
        if 'results' in data and len(data['results']) > 0:
            for sighting in data['results']:
                lat = sighting.get('decimalLatitude')
                lon = sighting.get('decimalLongitude')
                
                if lat and lon:
                    insert_query = """
                        INSERT INTO sightings (species_id, latitude, longitude, count, sighting_date)
                        VALUES (%s, %s, %s, %s, %s)
                    """
                    today = datetime.today().strftime('%Y-%m-%d')
                    cursor.execute(insert_query, (species_id, lat, lon, 1, today))
                    sightings_added += 1
            
            db.commit() 
            print(f"  -> SUCCESS! Added {sightings_added} locations.")
            total_sightings_added += sightings_added
        else:
            print(f"  -> Bummer. GBIF couldn't find exact coordinates for '{search_name}'.")
            
    except Exception as e:
        print(f"  -> Error fetching data for {search_name}: {e}")

print(f"\nAll done! Added a grand total of {total_sightings_added} missing locations to your map.")
db.close()