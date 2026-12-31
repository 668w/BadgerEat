"""FastAPI entry point. The recommender module owns all scoring logic."""
from typing import Dict

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, FiniteFloat

if __package__:
    from .recommender_model import InvalidPreferences, recommend_restaurants
else:
    from recommender_model import InvalidPreferences, recommend_restaurants

app = FastAPI(title="BadgerEat Recommendation API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class UserPreferences(BaseModel):
    cuisine: str = Field(min_length=1)
    budget: int = Field(ge=1, le=4)
    max_distance: FiniteFloat = Field(gt=0)
    takeout: bool
    weights: Dict[str, FiniteFloat] = Field(default_factory=dict)


@app.post("/api/recommend")
def recommend(prefs: UserPreferences):
    preferences = prefs.model_dump()
    try:
        results = recommend_restaurants(preferences, top_n=2)
    except InvalidPreferences as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=503,
            detail="Restaurant dataset unavailable. Follow the README to build it or start in demo mode.",
        ) from exc
    except ValueError as exc:
        raise HTTPException(status_code=503, detail="Restaurant dataset is invalid; check the data setup.") from exc
    return results.to_dict(orient="records")
