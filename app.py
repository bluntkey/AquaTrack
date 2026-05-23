from flask import Flask, render_template, jsonify, request, redirect, url_for
import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Connect to the database
db = mysql.connector.connect(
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
    cursor.execute("SELECT DISTINCT endangered_status FROM species WHERE endangered_status IS NOT NULL")
    unique_statuses = [row['endangered_status'] for row in cursor.fetchall()]
    db.close()
    return render_template('map.html', statuses=unique_statuses)


@app.route('/api/data')
def map_data():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    search_word = request.args.get('search', '')
    status_filter = request.args.get('status', 'All')

    query = """
        SELECT sightings.latitude, sightings.longitude, sightings.count, sightings.sighting_date,
               species.name, species.habitat, species.endangered_status, species.image_url 
        FROM sightings 
        JOIN species ON sightings.species_id = species.id
        WHERE species.name LIKE %s
    """

    params = [f"%{search_word}%"]

    if status_filter != 'All':
        query += " AND species.endangered_status = %s"
        params.append(status_filter)
        
    cursor.execute(query, tuple(params))
    data = cursor.fetchall()
    
    db.close()
    return jsonify(data)

# Page 2: The Raw Database View
@app.route('/admin')
def admin():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    
    cursor.execute("SELECT * FROM species")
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

# Page 4: Report a Sighting (User Submissions)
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

        insert_query = """
            INSERT INTO sightings (species_id, latitude, longitude, count, sighting_date)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(insert_query, (species_id, lat, lon, count, date))
        db.commit()
        db.close()

        return redirect(url_for('home'))

    cursor.execute("SELECT id, name FROM species ORDER BY name")
    species_list = cursor.fetchall()
    db.close()
    
    return render_template('report.html', species=species_list)

# Page 5: Data Analytics Dashboard
@app.route('/dashboard')
def dashboard():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT endangered_status, COUNT(*) as count 
        FROM species 
        WHERE endangered_status IS NOT NULL 
        GROUP BY endangered_status
    """)
    status_data = cursor.fetchall()

    cursor.execute("""
        SELECT species.name, SUM(sightings.count) as total_seen 
        FROM sightings 
        JOIN species ON sightings.species_id = species.id 
        GROUP BY species.name 
        ORDER BY total_seen DESC 
        LIMIT 5
    """)
    sightings_data = cursor.fetchall()
    
    db.close()

    return render_template('dashboard.html', status_data=status_data, sightings_data=sightings_data)
    
if __name__ == '__main__':
    app.run(debug=True)