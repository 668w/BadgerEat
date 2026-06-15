from pathlib import Path #handles file paths across Mac / Windows / different folders.
import ast #safely converts text into Python objects
import importlib 

import numpy as np
import pandas as pd

import recommender_model



# 1. Load cleaned Yelp CSV （clean_philly_restaurants.csv）

BASE_DIR = Path(__file__).parent 
#__file__ is the path of the current script
#parent is the upper-level folder containing the script
# so this sets BASE_DIR to the folder containing this script.

raw_path = BASE_DIR / "clean_philly_restaurants.csv"
data_dir = BASE_DIR / "data"#拼接一个 data 文件夹的路径
data_dir.mkdir(exist_ok=True)#如果 data 文件夹不存在就自动创建，已存在则跳过（不报错）

output_path = data_dir / "philly_restaurants.csv"

df = pd.read_csv(raw_path)
#df = pd.read_csv('/Users/john/project/clean_philly_restaurants.csv')硬编码路径，只在本地电脑上能跑。

# manual correction for a known mislabeling issue:
corrections = {
    'Chima Steakhouse': 'brazilian'
}
df['category'] = df.apply(
    lambda row: corrections.get(row['name'], row['category']), axis=1
)

# check the correction worked:
result = df[df['category'] == 'brazilian']
print(result)


# 2. Apply functions

def parse_attributes(value):
    """
    转换Yelp属性从字符串到Python字典。
    Convert Yelp attributes from string into Python dictionary.
    If missing or broken, return empty dictionary.
    """
    if pd.isna(value):
        return {}

    try:
        return ast.literal_eval(value)
    except Exception:
        return {}


def extract_price_level(attributes):
    """
    价格水平
    Extract Yelp price level:
    RestaurantsPriceRange2:
        1 = cheap
        2 = moderate
        3 = expensive
        4 = very expensive
    """
    attrs = parse_attributes(attributes)
    price = attrs.get("RestaurantsPriceRange2")

    try:
        return int(price)
    except Exception:
        return np.nan


def extract_takeout(attributes):
    """
    是否支持外卖（takeout）：
    Extract whether the restaurant supports takeout.
    Return:
        1 = yes
        0 = no / unknown
    """
    attrs = parse_attributes(attributes)
    takeout = attrs.get("RestaurantsTakeOut")

    if str(takeout).lower() == "true":
        return 1
    else:
        return 0


def extract_cuisine(categories):
    """
    提取餐厅类型（cuisine）标签。
    Convert Yelp categories into one simple cuisine label.
    This makes the data match your cuisine_score() function.
    """
    if pd.isna(categories):
        return "other"

    text = categories.lower()

    cuisine_keywords = {
        "japanese": ["japanese", "sushi", "ramen"],
        "chinese": ["chinese", "dim sum", "szechuan", "cantonese"],
        "korean": ["korean"],
        "thai": ["thai"],
        "vietnamese": ["vietnamese", "pho"],
        "mexican": ["mexican", "tacos"],
        "indian": ["indian"],
        "italian": ["italian", "pasta"],
        "pizza": ["pizza"],
        "burger": ["burgers", "burger"],
        "sandwich": ["sandwiches", "sandwich"],
        "cafe": ["cafes", "coffee", "coffee & tea"],
        "bakery": ["bakeries", "bakery"],
        "dessert": ["desserts", "ice cream", "bubble tea"],
        "salad": ["salad"],
        "fast food": ["fast food"],
        "american": ["american"],
    }

    for cuisine, keywords in cuisine_keywords.items():
        for keyword in keywords:
            if keyword in text:
                return cuisine

    return "other"


def fast_food_score(categories):
    """
    预测是否是快餐 / 出餐快的餐厅。
    Estimate whether a place is quick/convenient.
    1.0 = very quick
    0.6 = somewhat quick
    0.3 = slower / unknown
    """
    if pd.isna(categories):
        return 0.3

    text = categories.lower()

    quick_keywords = [
        "fast food",
        "sandwich",
        "burger",
        "pizza",
        "coffee",
        "bubble tea",
        "bakeries",
        "desserts",
        "cafes",
        "juice bars",
    ]

    for keyword in quick_keywords:
        if keyword in text:
            return 1.0

    casual_keywords = [
        "mexican",
        "chinese",
        "thai",
        "vietnamese",
        "korean",
        "japanese",
    ]

    for keyword in casual_keywords:
        if keyword in text:
            return 0.6

    return 0.3


def haversine_miles(lat1, lon1, lat2, lon2):
    """
    计算两个纬度/经度点之间的距离（单位：英里）。
    Calculate distance in miles between two latitude/longitude points.
    """
    R = 3958.8

    lat1 = np.radians(lat1)
    lon1 = np.radians(lon1)
    lat2 = np.radians(lat2)
    lon2 = np.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        np.sin(dlat / 2) ** 2
        + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    )

    return 2 * R * np.arcsin(np.sqrt(a))



# 3. Choose campus center

# Example: UPenn / University City area.
# it can be changed this later.

campus_lat = 39.9523
campus_lon = -75.1937



# 4. Build model-ready dataset


model_df = pd.DataFrame()

model_df["id"] = df["business_id"]
model_df["name"] = df["name"]
model_df["cuisine"] = df["categories"].apply(extract_cuisine)
model_df["price_level"] = df["attributes"].apply(extract_price_level)
model_df["rating"] = df["stars"]
model_df["review_count"] = df["review_count"]
model_df["distance_miles"] = haversine_miles(
    campus_lat,
    campus_lon,
    df["latitude"],
    df["longitude"]
)

model_df["latitude"] = df["latitude"]
model_df["longitude"] = df["longitude"]

model_df["takeout"] = df["attributes"].apply(extract_takeout)
model_df["fast_food_score"] = df["categories"].apply(fast_food_score)
model_df["is_open"] = df["is_open"]

# Keep useful original info too
model_df["address"] = df["address"]
model_df["categories"] = df["categories"]


# 5. Clean missing values,drop rows missing critical info, reset index.


model_df["price_level"] = model_df["price_level"].fillna(2).astype(int)
model_df["takeout"] = model_df["takeout"].fillna(0).astype(int)
model_df["fast_food_score"] = model_df["fast_food_score"].fillna(0.3)
model_df["distance_miles"] = model_df["distance_miles"].fillna(999)

model_df = model_df.dropna(
    subset=[
        "id",
        "name",
        "cuisine",
        "rating",
        "review_count",
        "distance_miles",
        "latitude",
        "longitude",
        "is_open",
    ]
).copy()

model_df = model_df.reset_index(drop=True)



# 6. Save as data/restaurants.csv


model_df.to_csv(output_path, index=False)

print(f"Saved model-ready data to: {output_path}")
print(model_df.head())



# 7. Run recommendation model
#运行推荐 — 基于用户偏好（日式菜、中等价格、2里以内、支持外卖）推荐 10 家餐厅


importlib.reload(recommender_model)

user_preferences = {
    "cuisine": "Japanese",
    "budget": 2,
    "max_distance": 2.0,
    "takeout": True,
}

recommendations = recommender_model.recommend_restaurants(
    user_preferences,
    top_n=10
)

print("\nBadgerEat Recommendations:\n")
print(recommendations.to_string(index=False))