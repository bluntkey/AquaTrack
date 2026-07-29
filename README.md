# AquaTrack - Global Marine Sightings Tracker

AquaTrack is a full-stack web application designed to track and visualize marine life sightings across the globe. Built from scratch using Python and MySQL, the platform provides an interactive way to map occurrence data and analyze sighting trends.

# Features
* **Interactive Global Map:** Visualization of marine life sightings with location markers.
* **Automated Data Pipeline:** Programmatic integration with the GBIF API to fetch and store verified, real-world sighting coordinates.
* **Community Crowdsourcing:** A dedicated form allowing users to submit new sightings directly to the database.
* **Dynamic Species Gallery:** A responsive image grid displaying marine species data managed by the database.

# Tech Stack
* **Backend:** Python, Flask
* **Database:** MySQL
* **Frontend:** HTML, CSS, JavaScript
* **APIs & Libraries:** GBIF API, Chart.js, Leaflet.js

# How to Run Locally
1. Clone this repository.
2. Install the required Python packages: `pip install flask mysql-connector-python requests python-dotenv`
3. Configure your local MySQL database and import your species data.
4. Create a `.env` file to securely store your database credentials (`DB_PASSWORD`).
5. Run the server: `python app.py`

# My Project

## Homepage

![homepage](images/homepage.png)

## Analytics Page

![analytics](images/analytics.png)

## Species Gallery

![speciesGallery](images/speciesGallery.png)