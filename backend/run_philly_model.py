"""Build the locally scored Philadelphia dataset from Yelp business JSON or CSV."""
import argparse
import ast
from pathlib import Path

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).parent
CAMPUS_LATITUDE = 39.9523
CAMPUS_LONGITUDE = -75.1937
FOOD_KEYWORDS = "Restaurants|Food|Coffee|Bubble Tea|Bakeries|Desserts|Ice Cream|Juice Bars"
REQUIRED_COLUMNS = [
    "business_id", "name", "address", "city", "latitude", "longitude", "stars",
    "review_count", "categories", "attributes", "is_open",
]


def parse_attributes(value):
    if isinstance(value, dict):
        return value
    if not isinstance(value, str):
        return {}
    try:
        parsed = ast.literal_eval(value)
    except (ValueError, SyntaxError, TypeError):
        return {}
    return parsed if isinstance(parsed, dict) else {}


def extract_price_level(attributes):
    try:
        price = int(parse_attributes(attributes).get("RestaurantsPriceRange2"))
    except (ValueError, TypeError):
        return 2
    return price if price in (1, 2, 3, 4) else 2


def extract_takeout(attributes):
    takeout = parse_attributes(attributes).get("RestaurantsTakeOut")
    return int(str(takeout).lower() == "true")


CUISINE_KEYWORDS = {
    "japanese": ["japanese", "sushi", "ramen"],
    "chinese": ["chinese", "dim sum", "szechuan", "cantonese"],
    "korean": ["korean"], "thai": ["thai"], "vietnamese": ["vietnamese", "pho"],
    "mexican": ["mexican", "tacos"], "indian": ["indian"],
    "italian": ["italian", "pasta"], "pizza": ["pizza"],
    "burger": ["burgers", "burger"], "sandwich": ["sandwiches", "sandwich"],
    "cafe": ["cafes", "coffee", "coffee & tea"], "bakery": ["bakeries", "bakery"],
    "dessert": ["desserts", "ice cream", "bubble tea"], "salad": ["salad"],
    "fast food": ["fast food"], "brazilian": ["brazilian"], "american": ["american"],
}


def extract_cuisine(categories):
    text = categories.lower() if isinstance(categories, str) else ""
    for cuisine, keywords in CUISINE_KEYWORDS.items():
        if any(keyword in text for keyword in keywords):
            return cuisine
    return "other"


def fast_food_score(categories):
    """Heuristic service-speed proxy based on venue categories, not observed wait time."""
    text = categories.lower() if isinstance(categories, str) else ""
    quick = ["fast food", "sandwich", "burger", "pizza", "coffee", "bubble tea",
             "bakeries", "desserts", "cafes", "juice bars"]
    casual = ["mexican", "chinese", "thai", "vietnamese", "korean", "japanese"]
    if any(word in text for word in quick):
        return 1.0
    if any(word in text for word in casual):
        return 0.6
    return 0.3


def haversine_miles(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + (
        np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    )
    return 2 * 3958.8 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def build_model_data(raw):
    """Filter open Philadelphia food businesses and create the model schema."""
    missing = set(REQUIRED_COLUMNS) - set(raw.columns)
    if missing:
        raise ValueError(f"Yelp input missing columns: {', '.join(sorted(missing))}")
    df = raw.loc[
        raw["city"].fillna("").str.strip().str.lower().eq("philadelphia")
        & raw["categories"].fillna("").str.contains(FOOD_KEYWORDS, case=False)
        & pd.to_numeric(raw["is_open"], errors="coerce").eq(1)
    ].copy()
    for col in ["latitude", "longitude", "stars", "review_count"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["business_id", "name", "latitude", "longitude", "stars", "review_count"])
    df = df.loc[
        np.isfinite(df[["latitude", "longitude", "stars", "review_count"]]).all(axis=1)
        & df["latitude"].between(-90, 90)
        & df["longitude"].between(-180, 180)
        & df["stars"].between(0, 5)
        & df["review_count"].ge(0)
    ].drop_duplicates(subset="business_id")
    return pd.DataFrame({
        "id": df["business_id"],
        "name": df["name"],
        "cuisine": df["categories"].apply(extract_cuisine),
        "price_level": df["attributes"].apply(extract_price_level),
        "rating": df["stars"],
        "review_count": df["review_count"],
        "distance_miles": haversine_miles(CAMPUS_LATITUDE, CAMPUS_LONGITUDE,
                                            df["latitude"], df["longitude"]),
        "latitude": df["latitude"],
        "longitude": df["longitude"],
        "takeout": df["attributes"].apply(extract_takeout),
        "fast_food_score": df["categories"].apply(fast_food_score),
        "is_open": 1,
        "address": df["address"],
        "categories": df["categories"],
    }).reset_index(drop=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=BASE_DIR / "clean_philly_restaurants.csv",
                        help="Yelp business JSON Lines file or locally cleaned CSV")
    parser.add_argument("--output", type=Path, default=BASE_DIR / "data" / "restaurants.csv")
    args = parser.parse_args()
    if args.input.suffix.lower() in {".json", ".jsonl", ".ndjson"}:
        raw = pd.read_json(args.input, lines=True)
    else:
        raw = pd.read_csv(args.input, encoding="utf-8")
    model_df = build_model_data(raw)
    if model_df.empty:
        parser.error("No valid open Philadelphia food businesses found in the input.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    model_df.to_csv(args.output, index=False)
    print(f"Saved {len(model_df):,} model-ready rows from {len(raw):,} input rows to {args.output}")


if __name__ == "__main__":
    main()
