from flask import Flask, render_template, jsonify, request, redirect, url_for
import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Connect to the database
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password=os.environ.get("DB_PASSWORD"),
        database="aquatrack"
)

# Page 1: The Map View
@app.route('/')
def home():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT status_name FROM conservation_statuses ORDER BY status_name")
    unique_statuses = [row['status_name'] for row in cursor.fetchall()]
    db.close()
    return render_template('map.html', statuses=unique_statuses)

@app.route('/api/data')
def map_data():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    search_word = request.args.get('search', '')
    status_filter = request.args.get('status', 'All')

    # Update the query to include h.habitat_name and h.avg_water_temp_c
    query = """
    SELECT 
        species.name, 
        species.scientific_name, 
        h.habitat_name AS habitat, 
        h.avg_water_temp_c,
        cs.status_name AS endangered_status, 
        ms.name AS sanctuary_name,
        species.image_url, 
        sightings.latitude, 
        sightings.longitude, 
        sightings.count, 
        sightings.sighting_date,
        u.username
    FROM sightings 
    JOIN species ON sightings.species_id = species.id 
    LEFT JOIN habitats h ON species.habitat_id = h.id
    LEFT JOIN conservation_statuses cs ON species.status_id = cs.id
    LEFT JOIN marine_sanctuaries ms ON species.sanctuary_id = ms.id
    LEFT JOIN users u ON sightings.user_id = u.id
    WHERE species.name LIKE %s
    """

    params = [f"%{search_word}%"]

    if status_filter != 'All':
        query += " AND cs.status_name = %s"
        params.append(status_filter)
        
    cursor.execute(query, tuple(params))
    data = cursor.fetchall()
    
    db.close()
    return jsonify(data)

@app.route('/report', methods=['GET', 'POST'])
def report_sighting():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    if request.method == 'POST':
        species_id = request.form['species_id']
        lat = request.form['latitude']
        lon = request.form['longitude']
        count = request.form['count']
        date = request.form['sighting_date']
        username = request.form.get('username', 'Anonymous Explorer')

        # Check if user exists, if not create them
        cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
        user_row = cursor.fetchone()
        if user_row:
            user_id = user_row['id']
        else:
            cursor.execute("INSERT INTO users (username) VALUES (%s)", (username,))
            user_id = cursor.lastrowid

        insert_query = """
            INSERT INTO sightings (species_id, latitude, longitude, count, sighting_date, user_id)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        cursor.execute(insert_query, (species_id, lat, lon, count, date, user_id))
        db.commit()
        db.close()

        return redirect(url_for('home'))

    cursor.execute("SELECT id, name FROM species ORDER BY name")
    species_list = cursor.fetchall()
    db.close()
    
    return render_template('report.html', species=species_list)

# Page 2: The Raw Database View
@app.route('/admin')
def admin():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT s.id, s.name, s.habitat, cs.status_name AS endangered_status 
        FROM species s
        LEFT JOIN conservation_statuses cs ON s.status_id = cs.id
    """)
    species_data = cursor.fetchall()
    
    db.close()
    return render_template('admin.html', data=species_data)

# Page 3: The Image Gallery View
@app.route('/gallery')
def gallery():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM species")
    species_data = cursor.fetchall()
    
    db.close()
    return render_template('gallery.html', data=species_data)

# Page 5: Data Analytics Dashboard
@app.route('/dashboard')
def dashboard():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT cs.status_name AS endangered_status, COUNT(*) as count 
        FROM species s
        JOIN conservation_statuses cs ON s.status_id = cs.id 
        GROUP BY cs.status_name
    """)
    status_data = cursor.fetchall()

    cursor.execute("""
        SELECT sp.name, SUM(si.count) as total_seen 
        FROM sightings si 
        JOIN species sp ON si.species_id = sp.id 
        GROUP BY sp.name 
        ORDER BY total_seen DESC 
        LIMIT 5
    """)
    sightings_data = cursor.fetchall()
    
    db.close()

    return render_template('dashboard.html', status_data=status_data, sightings_data=sightings_data)
    
if __name__ == '__main__':
    app.run(debug=True)