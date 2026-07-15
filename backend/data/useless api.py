import os
import requests
from dotenv import load_dotenv

load_dotenv()

GEOAPIFY_API_KEY = os.getenv("GEOAPIFY_API_KEY")

GEOAPIFY_PLACES_URL = "https://api.geoapify.com/v2/places"

#api_key = os.getenv("YELP_API_KEY")

#.env 文件保存 API key
#dotenv 读取 .env
#os.getenv() 拿到 API key
#requests 用这个 key 去调用 Yelp API

headers = {
    "Authorization": f"Bearer {GEOAPIFY_API_KEY}",
    "accept": "application/json"
}

params = {
    "latitude": 43.0731,
    "longitude": -89.4012,
    "term": "restaurants",
    "limit": 5
}

response = requests.get(
    "https://api.yelp.com/v3/businesses/search",
    headers=headers,
    params=params
)

print(response.status_code)
print(response.json())