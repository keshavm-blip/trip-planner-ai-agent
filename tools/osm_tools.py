import requests
import streamlit as st
from typing import List, Dict, Tuple

# Required header for OpenStreetMap APIs
HEADERS = {
    "User-Agent": "TripPlannerAI/1.0 (mirjapurkark07@gmail.com)"
}

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OVERPASS_URL = "https://overpass-api.de/api/interpreter"


# -----------------------------
# 1️⃣ Geocode City Name
# -----------------------------
@st.cache_data(show_spinner=False)
def geocode_city(city_name: str) -> Tuple[float, float]:
    """
    Convert city name to latitude and longitude using Nominatim API.
    """

    params = {
        "q": city_name,
        "format": "json",
        "limit": 1
    }

    response = requests.get(NOMINATIM_URL, params=params, headers=HEADERS)

    if response.status_code != 200:
        raise Exception("Error contacting Nominatim API")

    data = response.json()

    if not data:
        raise ValueError(f"City '{city_name}' not found.")

    return float(data[0]["lat"]), float(data[0]["lon"])


# -----------------------------
# 2️⃣ Interest Mapping
# -----------------------------
INTEREST_TAG_MAPPING = {
    "outdoors": [
        ('leisure', 'park'),
        ('natural', 'peak'),
        ('natural', 'beach')
    ],
    "food": [
        ('amenity', 'restaurant'),
        ('amenity', 'cafe'),
        ('amenity', 'bar')
    ],
    "history": [
        ('tourism', 'museum'),
        ('historic', 'monument'),
        ('historic', 'castle')
    ],
    "culture": [
        ('tourism', 'attraction'),
        ('amenity', 'theatre')
    ]
}


# -----------------------------
# 3️⃣ Build Overpass Query
# -----------------------------
def build_overpass_query(lat: float, lon: float, tags: List[Tuple[str, str]], radius: int = 3000) -> str:
    """
    Build Overpass QL query dynamically.
    """

    query_parts = []

    for key, value in tags:
        query_parts.append(
            f'node["{key}"="{value}"](around:{radius},{lat},{lon});'
        )

    query_body = "\n".join(query_parts)

    full_query = f"""
    [out:json];
    (
        {query_body}
    );
    out body;
    """

    return full_query


# -----------------------------
# 4️⃣ Fetch POIs from Overpass
# -----------------------------
@st.cache_data(show_spinner=False)
def fetch_pois(lat: float, lon: float, interest: str) -> List[Dict]:
    """
    Fetch POIs based on user interest.
    """

    if interest not in INTEREST_TAG_MAPPING:
        raise ValueError(f"Unsupported interest category: {interest}")

    tags = INTEREST_TAG_MAPPING[interest]

    query = build_overpass_query(lat, lon, tags)

    response = requests.post(OVERPASS_URL, data=query, headers=HEADERS)

    if response.status_code != 200:
        raise Exception("Error contacting Overpass API")

    data = response.json()

    pois = []

    for element in data.get("elements", []):
        name = element.get("tags", {}).get("name")

        if name:
            pois.append({
                "poi_id": element.get("id"),
                "name": name,
                "lat": element.get("lat"),
                "lon": element.get("lon"),
                "category": interest
            })

    return pois


# -----------------------------
# 5️⃣ Main Tool Function
# -----------------------------
def search_pois(city: str, interest: str) -> List[Dict]:
    """
    Tool callable by AI agent.
    """

    lat, lon = geocode_city(city)
    pois = fetch_pois(lat, lon, interest)

    return pois
