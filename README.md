# BadgerEat

BadgerEat is a two-person student project for ranking restaurants according to cuisine, budget, distance, service speed, ratings and takeout preference. A FastAPI backend computes a weighted ranking and a React frontend displays the results and restaurant locations on a map.

The current scoring dataset is **Philadelphia**, with straight-line distance from a reference point in University City (39.9523, -75.1937). The project originally targeted UW–Madison students; the separate Madison OpenStreetMap extraction is exploratory and is not used by the current ranking model. OpenStreetMap/CARTO provide the map tiles.

## Quick start (synthetic demo)

Prerequisites: Python 3.10+ and a Node.js version supported by the project's Vite dependency.

From the repository root, set up the backend:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
BADGEREAT_DATA_PATH=backend/data/restaurants_demo.csv python -m uvicorn backend.main:app --reload
```

The included demo CSV contains **fictional** restaurants and artificial attributes for development and testing. It does not represent actual venues, ratings or distances. For Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`, then set `$env:BADGEREAT_DATA_PATH = "backend/data/restaurants_demo.csv"` and run the uvicorn command without the environment variable prefix.

API documentation: http://localhost:8000/docs

In a second terminal:

```bash
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173. Search with cuisine `Japanese`, budget `2` and maximum distance `2` miles to try the demo.

## Build the actual dataset locally

Obtain the Yelp Open Dataset business JSON Lines file through Yelp's official dataset access process and comply with the applicable dataset terms. Do not commit raw or derived Yelp data.

From the repository root:

```bash
python backend/run_philly_model.py --input /path/to/yelp_academic_dataset_business.json
python -m uvicorn backend.main:app --reload
```

The builder also accepts a locally cleaned Yelp CSV. It filters to open food businesses in Philadelphia, derives cuisine, price level, takeout and a heuristic speed proxy, computes Haversine distance, validates critical numerics and removes duplicate business IDs. It writes `backend/data/restaurants.csv`, which is ignored by Git and is the default API input. The notebook in `backend/data/Yelp JSON/` records the original exploratory filtering steps.

If the previous demo environment variable is still set, unset it before running on the real dataset. Missing or invalid data returns an HTTP 503 with setup guidance rather than an unhandled error.

## Recommendation model

- Six weighted factors: cuisine, distance, budget, speed, rating, and takeout.
- Weights are normalized to sum to one. Missing weights use their defaults; all-zero weights fall back to the defaults. Negative or unknown weights are rejected.
- Closed businesses and those beyond the maximum requested distance are excluded before scoring.
- Rating combines the star rating with a capped log-scaled review-count bonus. Speed is a category-derived heuristic, not measured wait time.
- Softmax converts scores to relative shares across eligible candidates. These shares are **not calibrated probabilities or evidence of recommendation accuracy**; sorting by raw score gives the same ranking.
- The API returns coordinates and IDs for map markers. The backend returns an empty array if no restaurants meet the distance constraint.

The six initial weights are 0.30 cuisine, 0.20 distance, 0.15 budget, 0.15 speed, 0.15 rating, and 0.05 takeout.

## Tests

From the repository root:

```bash
python -m pip install -r backend/requirements-dev.txt
python -m pytest backend/tests -v
```

Tests use fictional fixtures and do not require Yelp data, account credentials, or network access. They cover validation, scoring, hard filters, the data builder, and API responses. They do not measure real-world recommendation relevance, latency, or deployment readiness.

## Project structure

```text
backend/
  main.py                  # FastAPI endpoint
  recommender_model.py     # Shared scoring and ranking
  run_philly_model.py      # Reproducible Yelp data preparation
  data/restaurants_demo.csv
  tests/
frontend/
  src/                     # React search and interactive map
```

## Team

**Jolin Wang:** restaurant data preparation, recommendation model, scoring design, FastAPI backend and API integration.

**Tyler Tang:** React frontend, search interface, interactive map, restaurant markers and map controls.
