import os
import requests
from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import logging
import datetime
from deep_translator import GoogleTranslator
from functools import wraps
from models.models import db, User, Itinerary, EmergencyService, PlaceInfo, Contact, init_db

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///travel_amigo.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your_secret_key')
app.config['SESSION_PERMANENT'] = False

init_db(app)
CORS(app)
logging.basicConfig(level=logging.INFO)

OPENWEATHER_API_KEY = os.environ.get('OPENWEATHER_API_KEY', '2d02709cf094b845973c039dbe8bcef9')
GOOGLE_API_KEY = os.environ.get('GOOGLE_API_KEY', 'your_google_api_key')


NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"

import requests

def geocode_location(place):
    if not place:
        return None, None

    try:
        response = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": place, "format": "json", "limit": 1},
            headers={"User-Agent": "travel-amigo-app"}  # Required by Nominatim
        )

        if response.status_code == 200:
            data = response.json()
            if data:
                return float(data[0]["lat"]), float(data[0]["lon"])
            else:
                print(f"No results for place: {place}")
        else:
            print(f"Geocoding failed: {response.status_code}")
    except Exception as e:
        print(f"Error geocoding {place}: {e}")

    return None, None


# Route to fetch itinerary and geocode places
@app.route('/api/update_itinerary/<int:user_id>', methods=['GET'])

def update_itinerary(user_id):
    itinerary = get_user_itinerary(user_id)
    for place in itinerary:
        # print(f"Geocoding location: {place['place']}")  # Log the place name
        if not place.get('latitude') or not place.get('longitude'):
            lat, lon = geocode_location(place['place'])
            if lat and lon:
                place['latitude'] = lat
                place['longitude'] = lon

    # Return only serializable fields
    return jsonify([{
        'place': p.get('place', ''),
        'date': p.get('date', ''),
        'notes': p.get('notes', ''),
        'latitude': p.get('latitude'),
        'longitude': p.get('longitude')
    } for p in itinerary])
def get_user_itinerary(user_id):
    itineraries = Itinerary.query.filter_by(user_id=user_id).all()
    return [{
        'place': i.place,
        'date': i.date,
        'notes': i.notes,
        'latitude': i.latitude,
        'longitude': i.longitude
    } for i in itineraries]


# ------------------ LOGIN DECORATOR ------------------
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized access'}), 401
        return f(*args, **kwargs)
    return decorated_function

# ------------------ BASIC ROUTES ------------------
@app.route('/')
def index():
    places = PlaceInfo.query.all()
    return render_template('home.html', places=places)

@app.route('/aboutus')
def aboutus():
    return render_template('aboutus.html')


# ------------------ WEATHER API WITH SUGGESTION ------------------
def suggest_clothing(temp, weather):
    if temp < 10:
        return "Wear heavy winter clothes, gloves, and a hat."
    elif temp < 20:
        return "Wear a jacket or sweater. It might be chilly."
    elif temp < 30:
        return "Light clothing is fine, but carry an umbrella if it's rainy."
    else:
        return "Wear summer clothes, stay hydrated, and use sunscreen."

@app.route('/api/weather', methods=['POST'])
def get_weather():
    data = request.json
    location = data.get('location')

    if not location:
        return jsonify({'error': 'Location is required'}), 400

    # Construct URL to call OpenWeather API
    url = f"https://api.openweathermap.org/data/2.5/weather?q={location}&appid={OPENWEATHER_API_KEY}&units=metric"
    response = requests.get(url)
    weather_data = response.json()

    # Check if API response is successful
    if response.status_code != 200:
        error_message = weather_data.get("message", "Could not fetch weather data.")
        return jsonify({"error": f"Weather fetching failed: {error_message}"}), 400

    # Extract relevant weather data
    temp = weather_data["main"]["temp"]
    weather = weather_data["weather"][0]["main"]
    description = weather_data["weather"][0]["description"]

    # Get clothing suggestion based on temperature
    suggestion = suggest_clothing(temp, weather)

    return jsonify({
        "location": location,
        "temperature": temp,
        "weather": weather,
        "description": description,
        "clothing_suggestion": suggestion
    })

# ------------------ ITINERARY API ------------------
@app.route('/api/itinerary/<int:user_id>', methods=['GET'])
@login_required
def get_itinerary(user_id):
    if user_id != session['user_id']:
        return jsonify({'error': 'Unauthorized'}), 403

    itinerary = Itinerary.query.filter_by(user_id=user_id).all()
    return jsonify([{
        'place': item.place,
        'date': item.date,
        'notes': item.notes,
        'latitude': item.latitude,
        'longitude': item.longitude
    } for item in itinerary])

@app.route('/api/itinerary/<int:user_id>', methods=['POST'])
@login_required
def save_itinerary(user_id):
    if user_id != session['user_id']:
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.get_json()
    plans = data.get('plans')

   # Itinerary.query.filter_by(user_id=user_id).delete()
    for plan in plans:
        new_itinerary = Itinerary(
            user_id=user_id,
            place=plan['place'],
            date=plan['date'],
            notes=plan['notes'],
            latitude=plan.get('latitude'),
            longitude=plan.get('longitude')
        )
        db.session.add(new_itinerary)

    db.session.commit()
    return jsonify({'message': 'Itinerary saved successfully'})

# ------------------ TRANSLATE API ------------------
@app.route('/api/translate', methods=['POST'])
def api_translate():
    data = request.get_json()
    text = data.get('text', '')
    target_lang = data.get('target_lang', '')

    try:
        translated = GoogleTranslator(source='auto', target=target_lang).translate(text)
        return jsonify({'translated_text': translated})
    except Exception as e:
        print("Translation error:", e)
        return jsonify({'translated_text': 'Translation failed.'}), 500

# ------------------ AUTH ROUTES ------------------
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')

        if User.query.filter((User.username == username) | (User.email == email)).first():
            return render_template('signup.html', error='Username or email already exists')

        user = User(username=username, email=email, password=password)
        db.session.add(user)
        db.session.commit()
        return render_template('login.html', message='Signup successful. Please log in.')

    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username, password=password).first()
        if user:
            session['user_id'] = user.id
            session['username'] = user.username
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='Invalid credentials, please try again.')
    return render_template('login.html')


@app.route('/contactus', methods=['GET', 'POST'])
def contactus():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        message = request.form['message']
        # Insert into database
        db.session.add(Contact(name=name, email=email, message=message))
        db.session.commit()
        return render_template('contactus.html', success=True)
    return render_template('contactus.html')

 
@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('username', None)
    return redirect(url_for('index'))

# ------------------ PAGE ROUTES ------------------
@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', username=session.get('username'))

@app.route('/itinerary', methods=['GET', 'POST'])
@login_required
def itinerary():
    return render_template('itinerary.html', user_id=session.get('user_id'))

@app.route('/emergency')
@login_required
def emergency():
    return render_template('emergency.html')

@app.route('/history')
@login_required
def history():
    # Get the current logged-in user ID
    user_id = session.get('user_id')
    
    # Query the itineraries for the logged-in user
    itineraries = Itinerary.query.filter_by(user_id=user_id).all()

    # Return the history page with the user's itineraries
    return render_template('history.html', itineraries=itineraries)

@app.route('/translate')
@login_required
def translate():
    return render_template('translate.html')

# @app.route('/navigation')
# @login_required
# def navigation():
#     return render_template('navigation.html')
@app.route('/navigation')
def navigation():
    user_id = session.get('user_id')  # Or wherever you're storing it
    return render_template('navigation.html', user_id=user_id)

@app.route('/basic_info/<place_name>') 
def basic_info(place_name):
    place = PlaceInfo.query.filter_by(name=place_name).first_or_404()
    return render_template('basic_info.html', place=place)

# ------------------ EMERGENCY SERVICES API ------------------
@app.route('/api/emergency/<int:user_id>', methods=['POST'])
@login_required
def emergency_services(user_id):
    if user_id != session.get('user_id'):
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.get_json()
    place_name = data.get('place')  # This is the selected place from itinerary
    service_type = data.get('type', 'hospital')

    if not place_name:
        return jsonify({'error': 'No place specified'}), 400

    # Step 1: Geocode the place name using OpenStreetMap Nominatim
    geocode_url = "https://nominatim.openstreetmap.org/search"
    geo_params = {
        'q': place_name,
        'format': 'json',
        'limit': 1
    }
    headers = {
        'User-Agent': 'TravelAmigoApp/1.0 (contact@example.com)'  # Replace with your contact info
    }

    geo_res = requests.get(geocode_url, params=geo_params, headers=headers)

    if geo_res.status_code != 200 or not geo_res.text.strip():
        return jsonify({'error': f"Failed to geocode {place_name}"}), 500

    try:
        geo_data = geo_res.json()
    except ValueError:
        return jsonify({'error': f"Invalid JSON response for geocoding {place_name}"}), 500

    if not geo_data:
        return jsonify({'error': f"No geocode result found for {place_name}"}), 404

    lat = geo_data[0]['lat']
    lon = geo_data[0]['lon']

    # Step 2: Query nearby services using Overpass API
    overpass_url = "https://overpass-api.de/api/interpreter"
    query = f"""
    [out:json][timeout:25];
    (
      node["amenity"="{service_type}"](around:5000,{lat},{lon});
      way["amenity"="{service_type}"](around:5000,{lat},{lon});
      relation["amenity"="{service_type}"](around:5000,{lat},{lon});
    );
    out center 5;
    """

    overpass_res = requests.post(overpass_url, data=query, headers=headers)
    if overpass_res.status_code != 200:
        return jsonify({'error': f"Overpass API request failed with code {overpass_res.status_code}"}), 500

    try:
        places = overpass_res.json().get('elements', [])[:5]
    except ValueError:
        return jsonify({'error': 'Invalid JSON response from Overpass API'}), 500

    results = []
    for p in places:
        name = p.get('tags', {}).get('name', 'Unknown')
        address = p.get('tags', {}).get('addr:full') or f"{p.get('tags', {}).get('addr:street', '')} {p.get('tags', {}).get('addr:city', '')}"
        results.append({
            'name': name,
            'address': address.strip(),
            'lat': p.get('lat') or p.get('center', {}).get('lat'),
            'lng': p.get('lon') or p.get('center', {}).get('lon')
        })

    return jsonify(results)

if __name__ == '__main__':
    app.run(debug=True)

with app.app_context():
    db.create_all()  # This command creates the tables if they don't exist yet
    print("Tables created successfully.")
