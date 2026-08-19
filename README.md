# BadgerEat

BadgerEat is a probability-based food recommendation system for UW–Madison students.

## Tools
Python, NumPy, Pandas, SQL, HTML, React(Javascript)

## Main Idea
Recommend restaurants based on location, budget, cuisine, speed, and user context.

# BadgerEat

BadgerEat is a restaurant recommendation web application. Users can search for restaurants based on their preferences, such as cuisine, budget, distance, rating, and takeout options. The backend calculates recommendation scores, and the frontend displays the results on a webpage with an interactive map.

## Tech Stack

- Frontend: React + Vite
- Backend: FastAPI
- Data: OpenStreetMap (accessed via Overpass API)
- Language: Python, JavaScript

## Run the Project

### 1. Start the Backend

Open a terminal and run:

```bash
cd backend
uvicorn main:app --reload
```

The backend will run at:

```
http://localhost:8000
```

API documentation:

```
http://localhost:8000/docs
```

---

### 2. Start the Frontend

Open another terminal and run:

```bash
cd frontend
npm install
npm run dev
```

The frontend will run at:

```
http://localhost:5173
```

Open the link in your browser to use the application.

## Features

- Search restaurants by cuisine
- Filter by budget and distance
- Adjust recommendation weights
- View restaurant locations on a map
- Display ratings and takeout availability

## Project Structure

```
BadgerEat/
├── backend/
│   ├── main.py
│   ├── recommender_model.py
│   └── data/
├── frontend/
│   ├── src/
│   └── package.json
└── README.md
```

## Team

### Jolin Wang

- Cleaned and processed the restaurant dataset
- Built the restaurant recommendation model
- Designed the scoring system for cuisine, distance, budget, rating, speed, and takeout
- Developed the FastAPI backend
- Connected the recommendation model to the frontend API

### Tyler Tang

- Built the React frontend
- Developed the search interface
- Added the interactive map
- Implemented restaurant markers and map controls
