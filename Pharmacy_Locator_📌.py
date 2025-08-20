import streamlit as st
import folium
from streamlit_folium import st_folium
import requests
import geocoder
# Your TomTom API Key
TOMTOM_API_KEY = "*******************"  # Replace with your actual TomTom API key

# Function to find nearby pharmacies using TomTom Search API
def find_pharmacies_nearby(lat, lon, radius=1000):
    url = f"https://api.tomtom.com/search/2/poiSearch/pharmacy.json"
    params = {
        'lat': lat,
        'lon': lon,
        'radius': radius,  # Radius in meters
        'limit': 10,  # Number of results
        'key': TOMTOM_API_KEY
    }

    try:
        response = requests.get(url, params=params)
        if response.status_code == 200:
            data = response.json()
            return data['results']  # Return the list of pharmacy locations
        else:
            st.error(f"Failed to fetch data. Status code: {response.status_code}")
            return []
    except requests.exceptions.RequestException as e:
        st.error(f"Request failed: {e}")
        return []

g = geocoder.ip('me')
loc=g.latlng
lat = (loc[0])
lon = (loc[1])
# Example coordinates (New York City)
latitude = lat
longitude = lon

# Call the function to get nearby pharmacies
pharmacies = find_pharmacies_nearby(latitude, longitude)

# Check if pharmacies are returned and proceed with map display
if pharmacies:
    # Create a folium map centered at the user's location
    pharmacy_map = folium.Map(location=[latitude, longitude], zoom_start=14)

    # Add markers for each pharmacy
    for pharmacy in pharmacies:
        # Extract the position (latitude, longitude) and name of the pharmacy
        position = pharmacy['position']
        lat, lon = position['lat'], position['lon']
        name = pharmacy['poi']['name']

        # Add marker to the map
        folium.Marker(
            [lat, lon],
            popup=name
        ).add_to(pharmacy_map)

    # Display the map in Streamlit
    st_folium(pharmacy_map, width=700, height=500)
else:
    st.warning("No pharmacies found nearby.")
