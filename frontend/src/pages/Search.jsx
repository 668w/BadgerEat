import { motion } from "framer-motion";
import { useState } from "react";
import Input from "../components/Input.jsx";
import Map from "../components/Map.jsx";

export default function Search() {
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [pressedSearch, setPress] = useState(null);

  const [weights, setWeights] = useState({
    weight_cuisine: 0.3,
    weight_budget: 0.15,
    weight_distance: 0.2,
    weight_speed: 0.15,
    weight_rating: 0.15,
    weight_takeout: 0.05,
  });

  async function handleSearch(e) {
    e.preventDefault();
    const form = e.currentTarget;
    setLoading(true);
    setError(null);
    setPress(true);

    try {
      const res = await fetch("/api/recommend", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          cuisine: form.cuisine.value,
          budget: Number(form.budget.value),
          speed: Number(form.speed.value),
          rating: Number(form.rating.value),
          max_distance: Number(form.distance.value),
          takeout: form.takeout.checked,
          weights: {
            cuisine: Number(form.weight_cuisine.value),
            distance: Number(form.weight_distance.value),
            budget: Number(form.weight_budget.value),
            speed: Number(form.weight_speed.value),
            rating: Number(form.weight_rating.value),
            takeout: Number(form.weight_takeout.value),
          },
        }),
      });
      const data = await res.json();
      console.log(data);
      setResults(data);
    } catch (err) {
      setError("Couldn't reach the server. Please try again later.");
      setResults([]);
    } finally {
      setLoading(false);
    }
  }

  const fields = [
    {
      name: "cuisine",
      placeholder: "Cuisine (e.g. Japanese)",
      weight: "weight_cuisine",
      defaultWeight: 0.3,
    },
    {
      name: "budget",
      placeholder: "Budget (1-4)",
      type: "number",
      weight: "weight_budget",
      defaultWeight: 0.15,
    },
    {
      name: "distance",
      placeholder: "Max distance (miles)",
      type: "number",
      weight: "weight_distance",
      defaultWeight: 0.2,
    },
    {
      name: "speed",
      placeholder: "Speed",
      type: "number",
      weight: "weight_speed",
      defaultWeight: 0.15,
    },
    {
      name: "rating",
      placeholder: "Rating (out of 5)",
      type: "number",
      step: "0.1",
      weight: "weight_rating",
      defaultWeight: 0.15,
    },
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      transition={{ duration: 0.3 }}
      style={{ display: "flex", gap: "20px", minHeight: "100%" }}
    >
      <form onSubmit={handleSearch} style={{ flex: 1 }}>
        <fieldset
          className="flex flex-col gap-4 border rounded-lg p-6 w-full max-w"
          style={{ padding: "1rem" }}
        >
          <legend>&ensp;&ensp;Preferences:&ensp;&ensp;</legend>
          {fields.map(
            ({
              name,
              placeholder,
              type = "text",
              step,
              weight,
              defaultWeight,
            }) => (
              <div key={name} className="flex items-center gap-3">
                <Input
                  name={name}
                  placeholder={placeholder}
                  type={type}
                  step={step}
                  className="flex-2 border rounded-lg"
                />
                <label className="flex items-center gap-2 text-sm text-gray-500 whitespace-nowrap">
                  Weight
                  <input
                    name={weight}
                    type="range"
                    min={0}
                    max={1}
                    step={0.01}
                    value={weights[weight]}
                    onChange={(e) =>
                      setWeights({
                        ...weights,
                        [weight]: Number(e.target.value),
                      })
                    }
                    className="w-24 accent-red-500"
                  />
                  <span className="w-8 text-right">{weights[weight]}</span>
                </label>
              </div>
            ),
          )}

          <label className="flex items-center gap-2 text-sm text-gray-600">
            <div className="flex items-center gap-2">
              <label className="flex items-center gap-2 text-sm text-gray-600">
                <input
                  name="takeout"
                  type="checkbox"
                  className="w-4 h-4 accent-red-500"
                />
                Takeout only
              </label>
              <label className="flex items-center gap-2 text-sm text-gray-500 whitespace-nowrap">
                Weight
                <input
                  name="weight_takeout"
                  type="range"
                  min={0}
                  max={1}
                  step={0.01}
                  value={weights.weight_takeout}
                  onChange={(e) =>
                    setWeights({
                      ...weights,
                      weight_takeout: Number(e.target.value),
                    })
                  }
                  className="w-24 accent-red-500"
                />
                <span className="w-8 text-right">{weights.weight_takeout}</span>
              </label>
            </div>
          </label>
        </fieldset>
        <div style={{ height: "30px" }}></div>
        <button
          type="submit"
          className="bg-blue-500 hover:bg-blue-600 text-white font-medium p-4 rounded-lg transition-colors"
          style={{ padding: "10px" }}
        >
          Find restaurants
        </button>
      </form>

      {pressedSearch && <div
        style={{
          flex: 2,
          border: "dotted white",
          borderRadius: "10px",
          padding: "1rem",
          minHeight: '80vh',
        }}
      >
        {pressedSearch && <p>Your recommendations will go here!</p>}
        {loading && <p>Finding recommendations...</p>}

        {error && <p className="text-red-500 mt-4">{error}</p>}

        {results.map((r) => (
          <div
            key={r.name}
            style={{ border: "1px solid #ccc", padding: 12, margin: "8px 0" }}
          >
            <strong>{r.name}</strong> — {r.cuisine}
            <br />
            {"$".repeat(r.price_level)} · {r.distance_miles} mi · ⭐ {r.rating}
          </div>
        ))}

        <div style={{height: '10px'}}/>

        <Map restaurants={results} />
      </div>
}
    </motion.div>
  );
}
