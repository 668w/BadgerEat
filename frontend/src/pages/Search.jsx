import { motion } from "framer-motion";
import { useState } from "react";
import Input from "../components/Input.jsx";
import Map from "../components/Map.jsx";

import bgPattern from "../assets/backgroundpattern.jpg"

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
    setResults([]);
    setPress(true);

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
      if (!res.ok) {
        const detail = typeof data.detail === "string" ? data.detail : "Please check your input values.";
        setError(detail);
        return;
      }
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
      defaultValue: "any",
      weight: "weight_cuisine",
    },
    {
      name: "budget",
      placeholder: "Budget (1-4)",
      type: "number",
      defaultValue: 2,
      min: 1,
      max: 4,
      weight: "weight_budget",
    },
    {
      name: "distance",
      placeholder: "Max distance (miles)",
      type: "number",
      defaultValue: 2,
      min: 0.1,
      step: "any",
      weight: "weight_distance",
    },
    {
      name: "speed",
      placeholder: "Favor faster service",
      weightOnly: true,
      weight: "weight_speed",
    },
    {
      name: "rating",
      placeholder: "Favor higher ratings",
      weightOnly: true,
      weight: "weight_rating",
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
      <form
        onSubmit={handleSearch}
        style={{
          flex: 1,
          backgroundColor: "#F7F7FF",
          borderRadius: "20px",
          padding: "2rem",
        }}
      >
        <fieldset
          style={{
            display: "flex",
            flexDirection: "column",
            gap: "16px",
            border: "1px solid #C5050C",
            borderWidth: "2px",
            borderRadius: "8px",
            padding: "1rem",
            width: "100%",
          }}
        >
          <legend style={{ color: "#1F1F1F" }}>
            &ensp;&ensp;Preferences:&ensp;&ensp;
          </legend>
          {fields.map(
            ({
              name,
              placeholder,
              type = "text",
              step,
              min,
              max,
              defaultValue,
              weight,
              weightOnly,
            }) => (
              <div
                key={name}
                style={{ display: "flex", alignItems: "center", gap: "12px" }}
              >
                {weightOnly ? (
                  <span style={{ flex: 2, color: "#4b5563" }}>{placeholder}</span>
                ) : (
                <Input
                  name={name}
                  placeholder={placeholder}
                  type={type}
                  step={step}
                  min={min}
                  max={max}
                  defaultValue={defaultValue}
                  required
                  style={{
                    flex: 2,
                    border: "1px solid #ccc",
                    borderRadius: "8px",
                    padding: "4px",
                  }}
                />
                )}
                <label
                  style={{
                    display: "flex",
                    alignItems: "center",
                    gap: "8px",
                    fontSize: "14px",
                    color: "#6b7280",
                    whiteSpace: "nowrap",
                  }}
                >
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
                    style={{ width: "96px", accentColor: "#ef4444" }}
                  />
                  <span style={{ width: "32px", textAlign: "right" }}>
                    {weights[weight]}
                  </span>
                </label>
              </div>
            ),
          )}

          <label
            style={{
              display: "flex",
              alignItems: "center",
              gap: "8px",
              fontSize: "14px",
              color: "#4b5563",
            }}
          >
            <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
              <label
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: "8px",
                  fontSize: "14px",
                  color: "#4b5563",
                }}
              >
                <input
                  name="takeout"
                  type="checkbox"
                  style={{
                    width: "16px",
                    height: "16px",
                    color: "white",
                    accentColor: "#ef4444",
                  }}
                />
                Prefer takeout
              </label>
              <label
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: "8px",
                  fontSize: "14px",
                  color: "#6b7280",
                  whiteSpace: "nowrap",
                }}
              >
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
                  style={{ width: "96px", accentColor: "#ef4444" }}
                />
                <span style={{ width: "32px", textAlign: "right" }}>
                  {weights.weight_takeout}
                </span>
              </label>
            </div>
          </label>
        </fieldset>
        <div style={{ height: "30px" }}></div>
        <button
          type="submit"
          style={{
            backgroundColor: "#FFBC42",
            color: "black",
            fontWeight: 500,
            padding: "10px",
            borderRadius: "8px",
            border: "none",
            cursor: "pointer",
          }}
        >
          Find restaurants!
        </button>
      </form>

      {pressedSearch && (
        <div
          style={{
            flex: 2,
            border: "dotted white",
            borderRadius: "10px",
            padding: "1rem",
            minHeight: "80vh",
            backgroundColor: "#F7F7F8",
          }}
        >
          <p>Philadelphia recommendations (distance from University City).</p>
          {!loading && !error && results.length === 0 && <p>No restaurants match your distance limit. Try a larger distance.</p>}
          {loading && <p>Finding recommendations...</p>}
          {error && (
            <p style={{ color: "#ef4444", marginTop: "8px" }}>{error}</p>
          )}

          {results.map((r) => (
            <div
              key={r.id}
              style={{ border: "1px solid #000", padding: 12, margin: "8px 0" }}
            >
              <strong>{r.name}</strong> — {r.cuisine}
              <br />
              {"$".repeat(r.price_level)} · {r.distance_miles} mi · ⭐{" "}
              {r.rating}
            </div>
          ))}

          <div style={{ height: "10px" }} />

          <div style={{ border: "2px solid #4A4A4A", borderRadius: "4px" }}>
            <Map restaurants={results} />
          </div>
        </div>
      )}
    </motion.div>
  );
}
