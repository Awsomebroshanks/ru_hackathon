import requests

API_KEY = "YOUR_GOOGLE_API_KEY"

def geocode_address(address):
    url = f"https://maps.googleapis.com/maps/api/geocode/json?address={address}&key={API_KEY}"
    r = requests.get(url).json()
    if r["status"] == "OK":
        loc = r["results"][0]["geometry"]["location"]
        return loc["lat"], loc["lng"]
    else:
        raise Exception("Geocoding failed: "+r["status"])

pickup = "RU Food Pantry, New Brunswick, NJ"
dropoff = "your mom"
pickup_coords = geocode_address(pickup)
dropoff_coords = geocode_address(dropoff)
print("Pickup:", pickup_coords, "Dropoff:", dropoff_coords)

def get_route(origin, destination):
    url = "https://maps.googleapis.com/maps/api/directions/json"
    params = {
        "origin": f"{origin[0]},{origin[1]}",
        "destination": f"{destination[0]},{destination[1]}",
        "key": API_KEY,
        "mode": "walking"  # campus robot; can be "driving" if needed
    }
    r = requests.get(url, params=params).json()
    if r["status"] != "OK":
        raise Exception("Directions failed: " + r["status"])
    route = r["routes"][0]["legs"][0]["steps"]
    waypoints = [(s["end_location"]["lat"], s["end_location"]["lng"]) for s in route]
    return waypoints

waypoints = get_route(pickup_coords, dropoff_coords)
print("Waypoints:", waypoints)
