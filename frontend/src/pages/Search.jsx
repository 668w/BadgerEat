import { motion } from "framer-motion";
import { useState } from "react";

export default function Search() {
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);

  async function handleSearch(e) {
    e.preventDefault();
    const form = e.currentTarget;
    setLoading(true);

    try {
      const res = await fetch("/api/recommend", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          cuisine: form.cuisine.value,
          budget: Number(form.budget.value),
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
      setResults(data);
    } catch (err) {
      console.error("Request failed:", err);
    } finally {
      setLoading(false);
    }
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      transition={{ duration: 0.3 }}
    >
      <h1>BadgerEat</h1>
      <form onSubmit={handleSearch}>
        <input name="cuisine" placeholder="Cuisine (e.g. Japanese)" />
        <input
          name="budget"
          type="number"
          min={1}
          max={4}
          placeholder="Budget 1-4"
        />
        <input
          name="distance"
          type="number"
          step="0.1"
          placeholder="Max miles"
        />
        <div style={{ display: "grid", gap: 8, margin: "12px 0" }}>
          <label>
            Cuisine weight
            <input
              name="weight_cuisine"
              type="number"
              min={0}
              max={1}
              step={0.01}
              defaultValue={0.3}
            />
          </label>
          <label>
            Distance weight
            <input
              name="weight_distance"
              type="number"
              min={0}
              max={1}
              step={0.01}
              defaultValue={0.2}
            />
          </label>
          <label>
            Budget weight
            <input
              name="weight_budget"
              type="number"
              min={0}
              max={1}
              step={0.01}
              defaultValue={0.15}
            />
          </label>
          <label>
            Speed weight
            <input
              name="weight_speed"
              type="number"
              min={0}
              max={1}
              step={0.01}
              defaultValue={0.15}
            />
          </label>
          <label>
            Rating weight
            <input
              name="weight_rating"
              type="number"
              min={0}
              max={1}
              step={0.01}
              defaultValue={0.15}
            />
          </label>
          <label>
            Takeout weight
            <input
              name="weight_takeout"
              type="number"
              min={0}
              max={1}
              step={0.01}
              defaultValue={0.05}
            />
          </label>
        </div>
        <label>
          <input name="takeout" type="checkbox" /> Takeout only
        </label>
        <button type="submit">Find restaurants</button>
      </form>

      {loading && <p>Finding recommendations...</p>}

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
    </motion.div>
  );
}
