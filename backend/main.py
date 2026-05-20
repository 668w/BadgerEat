from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from pydantic import BaseModel
import numpy as np
import pandas as pd

def softmax(scores, temperature=0.5):
    """
    Convert raw scores into softmax probabilities.
    temperature<1 makes the top choices stand out more
    
    Formula:
        P_i = exp(score_i / T) / sum_j exp(score_j / T)

    where:
        score_i = raw score of item i
        T = temperature
    """

    scores = np.array(scores)
    exp_scores = np.exp(scores / temperature)
    Pi = exp_scores / np.sum(exp_scores)
    return Pi


def cuisine_score(restaurant_cuisine, user_cuisine):
    """
    Score cuisine match.
    1.0 = exact match
    0.5 = related or acceptable
    0 = bad match
    """
    if user_cuisine.lower() == "any":
        return 1.0

    if restaurant_cuisine.lower() == user_cuisine.lower():
        return 1.0

    related_match_groups = {
        "asian": ["chinese", "japanese", "korean", "thai", "vietnamese"],
        "quick":["sandwich", "burger", "mexican", "cafe"],
        "fast food": ["sandwich", "burger", "mexican", "cafe"],
        "healthy": ["healthy", "salad", "cafe"],
    }

    for group, cuisines in related_match_groups.items():
        if user_cuisine.lower() == group and restaurant_cuisine.lower() in cuisines:
            return 0.5

    return 0.2


def budget_score(price_level, user_budget):
    """
    price_level:
    1 = cheap $
    2 = moderate $$
    3 = expensive $$$
    4 = very expensive $$$$
    """
    difference = abs(price_level - user_budget)

    if difference == 0:
        return 1.0
    elif difference == 1:
        return 0.6
    elif difference == 2:
        return 0.3
    elif difference == 3:
        return 0.1
    else:
        return 0.0


def distance_score(distance, max_distance):
    """
    Closer restaurants get higher scores.
    If distance is larger than max_distance, score becomes 0.
    """
    if distance > max_distance:
        return 0.0
    return 1 - distance / max_distance


def rating_score(rating, review_count):
    """
    Rating is normalized from 0 to 1.
    Review count gives a small trust bonus.
    """
    normalized_rating = rating / 5
    review_bonus = min(np.log1p(review_count) / 8, 1)
    return 0.8 * normalized_rating + 0.2 * review_bonus


def recommend_restaurants(user_preferences, top_n=2):
    data_path = Path(__file__).parent / "data" / "restaurants.csv"
    df = pd.read_csv(data_path, encoding="latin1")
    df = df.dropna(subset=["id", "name", "cuisine"]).copy()

    numeric_columns = [
        "price_level",
        "rating",
        "review_count",
        "distance_miles",
        "takeout",
        "fast_food_score",
        "is_open",
    ]
    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df = df.dropna(subset=numeric_columns)

    # Hard filter: remove closed restaurants
    df = df[df["is_open"] == 1].copy()

    scores = []

    for _, row in df.iterrows():
        f_cuisine = cuisine_score(row["cuisine"], user_preferences["cuisine"])
        f_budget = budget_score(row["price_level"], user_preferences["budget"])
        f_distance = distance_score(row["distance_miles"], user_preferences["max_distance"])
        f_speed = row["fast_food_score"]
        f_rating = rating_score(row["rating"], row["review_count"])
        f_takeout = row["takeout"] if user_preferences["takeout"] else 1.0

        # Default student-focused weights
        score = (
            0.30 * f_cuisine +
            0.20 * f_distance +
            0.15 * f_budget +
            0.15 * f_speed +
            0.15 * f_rating +
            0.05 * f_takeout
        )

        scores.append(score)

    df["score"] = scores
    df["probability"] = softmax(df["score"])

    result = df.sort_values("probability", ascending=False).head(top_n)

    return result[
        [
            "name",
            "cuisine",
            "price_level",
            "rating",
            "distance_miles",
            "score",
            "probability",
        ]
    ]


if __name__ == "__main__":
    user_preferences = {
        "cuisine": "Japanese",
        "budget": 2,
        "max_distance": 1.0,
        "takeout": True,
    }

    recommendations = recommend_restaurants(user_preferences)

    print("\nBadgerEat Recommendations:\n")
    print(recommendations.to_string(index=False))


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # React dev server
    allow_methods=["*"],
    allow_headers=["*"],
)

class UserPreferences(BaseModel):
    cuisine: str
    budget: int
    max_distance: float
    takeout: bool


@app.post("/api/recommend")
def recommend(prefs: UserPreferences):
    results = recommend_restaurants(prefs.dict())
    return results.to_dict(orient="records")
