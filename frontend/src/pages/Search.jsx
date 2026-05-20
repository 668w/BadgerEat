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
