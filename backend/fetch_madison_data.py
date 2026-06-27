import requests
import pandas as pd

query = """
[out:json][timeout:60];
area["name"="Madison"]["admin_level"="8"]["boundary"="administrative"]->.searchArea;
(
  node["amenity"="restaurant"](area.searchArea);
  way["amenity"="restaurant"](area.searchArea);
);
out center tags;
"""

response = requests.post(
    "https://overpass.kumi.systems/api/interpreter",
    data={"data": query},
    headers={"User-Agent": "BadgerEat-Student-Project/1.0"}
)
print(response.status_code)
print(response.text[:500])

data = response.json()

rows = []
for el in data["elements"]:
    tags = el.get("tags", {})
    lat = el.get("lat") or el.get("center", {}).get("lat")
    lon = el.get("lon") or el.get("center", {}).get("lon")

    rows.append({
        "id": el["id"],
        "name": tags.get("name", "Unknown"),
        "cuisine": tags.get("cuisine", "other"),
        "latitude": lat,
        "longitude": lon,
        "address": tags.get("addr:street", ""),
        "takeout": 1 if tags.get("takeaway") == "yes" else 0,
    })

df = pd.DataFrame(rows)
df = df.dropna(subset=["latitude", "longitude", "name"])
df.to_csv("data/madison_restaurants_raw.csv", index=False)

print(f"Saved {len(df)} restaurants to data/madison_restaurants_raw.csv")
print(df.head())