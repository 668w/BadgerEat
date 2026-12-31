"""Regression checks for the ranking logic, data preparation and API."""
import math
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd
from fastapi.testclient import TestClient

from backend.main import app
from backend.recommender_model import (
    DEFAULT_WEIGHTS,
    RESULT_COLUMNS,
    clean_restaurants,
    cuisine_score,
    distance_score,
    normalize_weights,
    rating_score,
    recommend_restaurants,
    softmax,
)
from backend.run_philly_model import build_model_data, extract_price_level, parse_attributes

DEMO = Path(__file__).resolve().parents[1] / "data" / "restaurants_demo.csv"
PREFS = {"cuisine": "Japanese", "budget": 2, "max_distance": 2.0, "takeout": True}


class WeightTests(unittest.TestCase):
    def test_defaults_sum_to_one(self):
        weights = normalize_weights()
        self.assertAlmostEqual(sum(weights.values()), 1)
        self.assertEqual(set(weights), set(DEFAULT_WEIGHTS))

    def test_custom_weights_normalize(self):
        weights = normalize_weights({key: 2.0 if key == "rating" else 0 for key in DEFAULT_WEIGHTS})
        self.assertEqual(weights["rating"], 1.0)
        self.assertAlmostEqual(sum(weights.values()), 1.0)

    def test_partial_weights_preserve_other_defaults(self):
        weights = normalize_weights({"rating": 0.8})
        self.assertAlmostEqual(sum(weights.values()), 1)
        self.assertGreater(weights["rating"], weights["cuisine"])

    def test_zero_weights_restore_defaults_without_mutating(self):
        weights = normalize_weights(dict.fromkeys(DEFAULT_WEIGHTS, 0))
        self.assertEqual(weights, DEFAULT_WEIGHTS)
        weights["rating"] = 100
        self.assertNotEqual(DEFAULT_WEIGHTS["rating"], 100)

    def test_invalid_weight_rejected(self):
        for bad in [-1, float("nan"), float("inf")]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                normalize_weights({"rating": bad})
        with self.assertRaises(ValueError):
            normalize_weights({"price": 1})

    def test_huge_finite_weights(self):
        weights = normalize_weights({key: 1e308 for key in DEFAULT_WEIGHTS})
        self.assertAlmostEqual(sum(weights.values()), 1.0)


class ScoringTests(unittest.TestCase):
    def test_cuisine_groups(self):
        self.assertEqual(cuisine_score("sushi", "any"), 1)
        self.assertEqual(cuisine_score("burger", "quick"), 0.5)
        self.assertEqual(cuisine_score("burger", "fast food"), 0.5)
        self.assertEqual(cuisine_score("Japanese", "japanese"), 1)

    def test_softmax_stability(self):
        shares = softmax([1000, 1001, 1002])
        self.assertTrue(all(math.isfinite(x) for x in shares))
        self.assertAlmostEqual(sum(shares), 1)
        self.assertGreater(shares[2], shares[1])
        self.assertEqual(len(softmax([])), 0)

    def test_distance_score_rejects_invalid_limit(self):
        for limit in [0, -1, float("inf")]:
            with self.subTest(limit=limit), self.assertRaises(ValueError):
                distance_score(1, limit)

    def test_rating_bonus_is_capped(self):
        self.assertLessEqual(rating_score(5, 10**10), 1)

    def test_filters_closed_and_distant(self):
        result = recommend_restaurants(PREFS, top_n=20, data_path=DEMO)
        self.assertTrue((result.distance_miles <= 2).all())
        self.assertNotIn("demo-5", result.id.values)
        self.assertNotIn("demo-6", result.id.values)
        self.assertEqual(len(result), 4)
        self.assertAlmostEqual(result.probability.sum(), 1)
        self.assertEqual(result.columns.tolist(), RESULT_COLUMNS)

    def test_empty_candidate_set(self):
        result = recommend_restaurants({**PREFS, "max_distance": 0.1}, data_path=DEMO)
        self.assertTrue(result.empty)
        self.assertEqual(result.columns.tolist(), RESULT_COLUMNS)

    def test_custom_weights_change_ranking(self):
        cuisine_only = {key: int(key == "cuisine") for key in DEFAULT_WEIGHTS}
        rating_only = {key: int(key == "rating") for key in DEFAULT_WEIGHTS}
        first = recommend_restaurants(PREFS, data_path=DEMO, weights=cuisine_only)
        second = recommend_restaurants(PREFS, data_path=DEMO, weights=rating_only)
        self.assertEqual(first.iloc[0].id, "demo-1")
        self.assertEqual(second.iloc[0].id, "demo-4")


class DataTests(unittest.TestCase):
    def test_dirty_rows_and_duplicates_removed(self):
        df = pd.read_csv(DEMO)
        bad = df.iloc[[0]].copy()
        bad["id"] = "bad-row"
        bad["rating"] = 100
        cleaned = clean_restaurants(pd.concat([df, df.iloc[[0]], bad]))
        self.assertEqual(len(cleaned), len(df))
        self.assertNotIn("bad-row", cleaned.id.values)

    def test_required_schema(self):
        with self.assertRaisesRegex(ValueError, "missing columns"):
            clean_restaurants(pd.DataFrame({"name": ["example"]}))

    def test_attributes_fallbacks(self):
        self.assertEqual(parse_attributes("[1, 2]"), {})
        self.assertEqual(parse_attributes({"RestaurantsTakeOut": True}), {"RestaurantsTakeOut": True})
        self.assertEqual(extract_price_level("malformed"), 2)
        self.assertEqual(extract_price_level({"RestaurantsPriceRange2": "9"}), 2)

    def test_yelp_builder_filters_and_derives_features(self):
        raw = pd.DataFrame([{
            "business_id": "test-1", "name": "Fictional Sushi", "address": "",
            "city": "Philadelphia", "latitude": 39.9523, "longitude": -75.1937,
            "stars": 4.5, "review_count": 50, "categories": "Restaurants, Japanese",
            "attributes": {"RestaurantsPriceRange2": "3", "RestaurantsTakeOut": "True"},
            "is_open": 1,
        }])
        other = raw.copy()
        other["business_id"] = "other"
        other["city"] = "Madison"
        closed = raw.copy()
        closed["business_id"] = "closed"
        closed["is_open"] = 0
        result = build_model_data(pd.concat([raw, raw, other, closed], ignore_index=True))
        self.assertEqual(len(result), 1)
        self.assertEqual(result.iloc[0].cuisine, "japanese")
        self.assertEqual(result.iloc[0].price_level, 3)
        self.assertEqual(result.iloc[0].takeout, 1)
        self.assertAlmostEqual(result.iloc[0].distance_miles, 0)


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_post_returns_ranked_coordinates(self):
        with patch.dict(os.environ, {"BADGEREAT_DATA_PATH": str(DEMO)}):
            response = self.client.post("/api/recommend", json=PREFS)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data), 2)
        self.assertIn("latitude", data[0])
        self.assertIn("longitude", data[0])
        self.assertGreaterEqual(data[0]["score"], data[1]["score"])
        self.assertTrue(all(r["distance_miles"] <= 2 for r in data))

    def test_no_matches_returns_empty_list(self):
        with patch.dict(os.environ, {"BADGEREAT_DATA_PATH": str(DEMO)}):
            response = self.client.post("/api/recommend", json={**PREFS, "max_distance": 0.1})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])

    def test_invalid_preferences_return_422(self):
        for changes in [{"budget": 0}, {"max_distance": 0}, {"weights": {"rating": -1}},
                        {"weights": {"unknown": 1}}]:
            with self.subTest(changes=changes), patch.dict(os.environ, {"BADGEREAT_DATA_PATH": str(DEMO)}):
                response = self.client.post("/api/recommend", json={**PREFS, **changes})
                self.assertEqual(response.status_code, 422)

    def test_missing_dataset_returns_503(self):
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {
            "BADGEREAT_DATA_PATH": str(Path(temp) / "missing.csv")
        }):
            response = self.client.post("/api/recommend", json=PREFS)
        self.assertEqual(response.status_code, 503)

    def test_invalid_dataset_returns_503(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "invalid.csv"
            path.write_text("name\nexample\n")
            with patch.dict(os.environ, {"BADGEREAT_DATA_PATH": str(path)}):
                response = self.client.post("/api/recommend", json=PREFS)
        self.assertEqual(response.status_code, 503)


if __name__ == "__main__":
    unittest.main()
