import os
import requests
from dotenv import load_dotenv
from formatter import format_trip_data
from math import radians, cos, sin, sqrt, atan2

load_dotenv()

# API Keys
GEOAPIFY_API_KEY = os.getenv("GEOAPIFY_API_KEY")
UNSPLASH_API_KEY = os.getenv("UNSPLASH_API_KEY")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")

# URLs
GEOCODE_URL = "https://api.geoapify.com/v1/geocode/search"
PLACES_URL = "https://api.geoapify.com/v2/places"


# Get city coordinates
def get_city_coordinates(city):

    params = {
        "text": city,
        "apiKey": GEOAPIFY_API_KEY,
        "limit": 1
    }

    try:
        res = requests.get(GEOCODE_URL, params=params)
        data = res.json()

        if not data.get("features"):
            return None, None

        props = data["features"][0]["properties"]

        return props["lat"], props["lon"]

    except:
        return None, None


# Fetch places
def fetch_places(lat, lon, category, limit=10):

    params = {
        "apiKey": GEOAPIFY_API_KEY,
        "categories": category,
        "filter": f"circle:{lon},{lat},20000",
        "limit": limit
    }

    try:
        res = requests.get(PLACES_URL, params=params)
        data = res.json()

        return data.get("features", [])

    except:
        return []


# Extract place
def extract_place(place):

    props = place.get("properties", {})

    return {
        "name": props.get("name"),
        "lat": props.get("lat"),
        "lon": props.get("lon")
    }


# Get Image
def get_place_image(place):

    url = "https://api.unsplash.com/search/photos"

    params = {
        "query": place,
        "client_id": UNSPLASH_API_KEY,
        "per_page": 1
    }

    try:
        res = requests.get(url, params=params)
        data = res.json()

        if data.get("results"):
            return data["results"][0]["urls"]["small"]

        return None

    except:
        return None


# Weather
def get_weather(city):

    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric"

    try:
        res = requests.get(url)
        data = res.json()

        if "main" not in data:
            return {
                "temp": "N/A",
                "desc": "Not available"
            }

        return {
            "temp": data["main"]["temp"],
            "desc": data["weather"][0]["description"]
        }

    except:
        return {
            "temp": "N/A",
            "desc": "Not available"
        }


# Generate itinerary
def generate_itinerary(attractions):

    itinerary = {}

    day = 1

    for i in range(0, len(attractions), 3):

        itinerary[f"Day {day}"] = attractions[i:i+3]

        day += 1

    return itinerary


# Best time
BEST_TIME = {
    "Ooty": "October to June",
    "Chennai": "November to February",
    "Kodaikanal": "September to May",
    "Delhi": "October to March",
    "Goa": "November to February",
    "Mumbai": "October to March"
}


# Distance
def calculate_distance(lat1, lon1, lat2, lon2):

    R = 6371

    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)

    a = sin(dlat/2)**2 + cos(radians(lat1)) * \
        cos(radians(lat2)) * sin(dlon/2)**2

    c = 2 * atan2(sqrt(a), sqrt(1-a))

    distance = R * c

    return round(distance, 2)


# Main Function
def get_trip_data(city):

    lat, lon = get_city_coordinates(city)

    if lat is None:
        return {}

    # Attractions
    attractions_raw = fetch_places(
        lat,
        lon,
        "tourism"
    )

    # Hotels (Broader Category FIX)
    hotels_raw = fetch_places(
        lat,
        lon,
        "accommodation"
    )

    attractions = [
        extract_place(p) for p in attractions_raw
        if extract_place(p)["name"]
    ]

    hotels = [
        extract_place(p) for p in hotels_raw
        if extract_place(p)["name"]
    ]

    # fallback if still empty
    if not hotels:
        hotels = attractions[:5]

    budget = hotels[:3]
    luxury = hotels[3:6]

    itinerary = generate_itinerary(
        [a["name"] for a in attractions]
    )

    weather = get_weather(city)

    best_time = BEST_TIME.get(city, "All year")

    return format_trip_data(
        city,
        attractions,
        hotels,
        budget,
        luxury,
        itinerary,
        weather,
        best_time,
        lat,
        lon
    )