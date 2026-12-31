"""Shared scoring and ranking logic for the BadgerEat API and CLI."""
import math
import os
from pathlib import Path

import numpy as np
import pandas as pd

DEFAULT_DATA_PATH = Path(__file__).parent / "data" / "restaurants.csv"
DEFAULT_WEIGHTS = {
    "cuisine": 0.30,
    "distance": 0.20,
    "budget": 0.15,
    "speed": 0.15,
    "rating": 0.15,
    "takeout": 0.05,
}
RESULT_COLUMNS = [
    "id", "name", "cuisine", "price_level", "rating", "distance_miles",
    "latitude", "longitude", "score", "probability",
]
NUMERIC_COLUMNS = [
    "price_level", "rating", "review_count", "distance_miles", "takeout",
    "fast_food_score", "is_open", "latitude", "longitude",
]
REQUIRED_COLUMNS = ["id", "name", "cuisine", *NUMERIC_COLUMNS]


class InvalidPreferences(ValueError):
    """Request parameters cannot be used for recommendation."""


def softmax(scores, temperature=0.5):
    """Convert finite scores to relative ranking shares, not calibrated probabilities."""
    values = np.asarray(scores, dtype=float)
    if not math.isfinite(temperature) or temperature <= 0:
        raise ValueError("temperature must be finite and positive")
    if not values.size:
        return values
    if not np.isfinite(values).all():
        raise ValueError("scores must be finite")
    exp_scores = np.exp((values - values.max()) / temperature)
    return exp_scores / exp_scores.sum()


def cuisine_score(restaurant_cuisine, user_cuisine):
    """Reward exact and related cuisine matches."""
    restaurant = str(restaurant_cuisine).strip().lower()
    preference = str(user_cuisine).strip().lower()
    if preference == "any" or restaurant == preference:
        return 1.0
    related = {
        "asian": ["chinese", "japanese", "korean", "thai", "vietnamese"],
        "quick": ["sandwich", "burger", "mexican", "cafe", "fast food"],
        "fast food": ["sandwich", "burger", "mexican", "cafe"],
        "healthy": ["healthy", "salad", "cafe"],
    }
    return 0.5 if restaurant in related.get(preference, []) else 0.2


def budget_score(price_level, user_budget):
    difference = abs(price_level - user_budget)
    return {0: 1.0, 1: 0.6, 2: 0.3, 3: 0.1}.get(difference, 0.0)


def distance_score(distance, max_distance):
    """Reward proximity within the requested maximum distance."""
    if not math.isfinite(max_distance) or max_distance <= 0:
        raise InvalidPreferences("max_distance must be finite and positive")
    return max(0.0, 1.0 - distance / max_distance)


def rating_score(rating, review_count):
    normalized_rating = rating / 5
    review_bonus = min(np.log1p(review_count) / 8, 1)
    return 0.8 * normalized_rating + 0.2 * review_bonus


def normalize_weights(weights=None):
    """Fill omitted keys with defaults and normalize once across all six factors.

    An all-zero set restores the defaults. Reject unknown, negative or nonfinite
    weights instead of producing invalid scores.
    """
    weights = weights or {}
    unknown = set(weights) - set(DEFAULT_WEIGHTS)
    if unknown:
        raise InvalidPreferences(f"Unknown weight: {', '.join(sorted(unknown))}")
    values = {key: float(weights.get(key, default)) for key, default in DEFAULT_WEIGHTS.items()}
    if any(not math.isfinite(value) or value < 0 for value in values.values()):
        raise InvalidPreferences("Weights must be finite and nonnegative")
    # Scale before summing to avoid overflow for very large valid weights.
    largest = max(values.values())
    if largest == 0:
        return DEFAULT_WEIGHTS.copy()
    scaled = {key: value / largest for key, value in values.items()}
    total = math.fsum(scaled.values())
    return {key: value / total for key, value in scaled.items()}


def clean_restaurants(df):
    """Validate schema, coerce numerics, and discard malformed or duplicate rows."""
    missing = set(REQUIRED_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Restaurant data missing columns: {', '.join(sorted(missing))}")
    df = df.dropna(subset=["id", "name", "cuisine"]).copy()
    for column in NUMERIC_COLUMNS:
        df[column] = pd.to_numeric(df[column], errors="coerce")
    df = df.dropna(subset=NUMERIC_COLUMNS)
    valid = (
        np.isfinite(df[NUMERIC_COLUMNS]).all(axis=1)
        & df["price_level"].isin([1, 2, 3, 4])
        & df["rating"].between(0, 5)
        & df["review_count"].ge(0)
        & df["distance_miles"].ge(0)
        & df["fast_food_score"].between(0, 1)
        & df["takeout"].isin([0, 1])
        & df["is_open"].isin([0, 1])
        & df["latitude"].between(-90, 90)
        & df["longitude"].between(-180, 180)
    )
    return df.loc[valid].drop_duplicates(subset="id").copy()


def load_restaurants(data_path=None):
    path = Path(data_path or os.getenv("BADGEREAT_DATA_PATH") or DEFAULT_DATA_PATH)
    if not path.is_file():
        raise FileNotFoundError(
            f"Restaurant dataset not found at {path}. See README for building the Yelp dataset or running the demo."
        )
    return clean_restaurants(pd.read_csv(path, encoding="utf-8"))


def recommend_restaurants(user_preferences, top_n=5, weights=None, *, data_path=None):
    """Rank eligible restaurants and return up to top_n results.

    Distance is a hard constraint; other factors influence ranking. Shares are
    calculated over all eligible candidates (not only the returned top N).
    """
    max_distance = float(user_preferences["max_distance"])
    if not math.isfinite(max_distance) or max_distance <= 0:
        raise InvalidPreferences("max_distance must be finite and positive")
    if not isinstance(top_n, int) or top_n < 1:
        raise InvalidPreferences("top_n must be a positive integer")
    score_weights = normalize_weights(
        user_preferences.get("weights") if weights is None else weights
    )
    df = load_restaurants(data_path)
    df = df.loc[(df["is_open"] == 1) & (df["distance_miles"] <= max_distance)].copy()
    if df.empty:
        return pd.DataFrame(columns=RESULT_COLUMNS)

    scores = []
    for _, row in df.iterrows():
        features = {
            "cuisine": cuisine_score(row["cuisine"], user_preferences["cuisine"]),
            "budget": budget_score(row["price_level"], user_preferences["budget"]),
            "distance": distance_score(row["distance_miles"], max_distance),
            "speed": row["fast_food_score"],
            "rating": rating_score(row["rating"], row["review_count"]),
            "takeout": row["takeout"] if user_preferences["takeout"] else 1.0,
        }
        scores.append(sum(score_weights[key] * features[key] for key in DEFAULT_WEIGHTS))

    df["score"] = scores
    df["probability"] = softmax(df["score"])
    return df.sort_values("score", ascending=False, kind="stable").head(top_n)[RESULT_COLUMNS]


if __name__ == "__main__":
    preferences = {"cuisine": "Japanese", "budget": 2, "max_distance": 2.0, "takeout": True}
    print(recommend_restaurants(preferences).to_string(index=False))
