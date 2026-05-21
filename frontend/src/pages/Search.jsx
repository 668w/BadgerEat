import { motion } from "framer-motion";
import { useState } from "react";
import Input from "../components/Input.jsx";

export default function Search() {
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  async function handleSearch(e) {
    e.preventDefault();
    const form = e.currentTarget;
    setLoading(true);
    setError(null);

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

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      transition={{ duration: 0.3 }}
    >
      <h1>BadgerEat</h1>
      <form onSubmit={handleSearch} className="flex flex-col gap-3">
        <Input name="cuisine" placeholder="Cuisine (e.g. Japanese)" />
        <Input name="budget" type="number" placeholder="Budget 1-4" />
        <Input
          name="distance"
          type="number"
          placeholder="Max distance (miles)"
        />
        <Input
          name="speed"
          type="number"
          placeholder="Speed"
          step="0.1"
        />
        <Input
          name="rating"
          type="number"
          placeholder="Rating (out of 5)"
          step="0.1"
        />
        <label>
          <input name="takeout" type="checkbox" /> Takeout only
        </label>
        <button type="submit">Find restaurants</button>
      </form>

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
    </motion.div>
  );
}
