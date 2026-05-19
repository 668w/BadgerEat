from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd
# paste all her existing functions here (softmax, cuisine_score, etc.)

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