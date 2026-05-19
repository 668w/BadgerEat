import { useState } from "react"

type Restaurant = {
  name: string
  cuisine: string
  price_level: number
  rating: number
  distance_miles: number
  score: number
}

export default function App() {
  const [results, setResults] = useState<Restaurant[]>([])
  const [loading, setLoading] = useState(false)

  async function handleSearch(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const form = e.currentTarget
    setLoading(true)

    const res = await fetch("/api/recommend", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        cuisine: form.cuisine.value,
        budget: Number(form.budget.value),
        max_distance: Number(form.distance.value),
        takeout: form.takeout.checked,
      }),
    })

    setResults(await res.json())
    setLoading(false)
  }

  return (
    <div style={{ maxWidth: 600, margin: "40px auto", padding: "0 20px" }}>
      <h1>BadgerEat</h1>
      <form onSubmit={handleSearch}>
        <input name="cuisine" placeholder="Cuisine (e.g. Japanese)" />
        <input name="budget" type="number" min={1} max={4} placeholder="Budget 1-4" />
        <input name="distance" type="number" step="0.1" placeholder="Max miles" />
        <label><input name="takeout" type="checkbox" /> Takeout only</label>
        <button type="submit">Find restaurants</button>
      </form>

      {loading && <p>Finding recommendations...</p>}

      {results.map((r) => (
        <div key={r.name} style={{ border: "1px solid #ccc", padding: 12, margin: "8px 0" }}>
          <strong>{r.name}</strong> — {r.cuisine}<br />
          {"$".repeat(r.price_level)} · {r.distance_miles} mi · ⭐ {r.rating}
        </div>
      ))}
    </div>
  )
}