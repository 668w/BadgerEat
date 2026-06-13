import {
  BrowserRouter,
  Routes,
  Route,
  Link,
  useLocation,
} from "react-router-dom";
import About from "../pages/About.jsx";
import Search from "../pages/Search.jsx";
import Map from "../components/Map.jsx";

import buckylogo from "../assets/buckylogo.png";

export default function Navbar() {
  return (
    <div
      id="navbar"
      style={{
        display: "flex",
        flexDirection: "row",
        alignItems: "center",
        justifyContent: "space-between",
        padding: "1.5rem 4rem",
        border: "none red",
        borderBottomStyle: "solid",
      }}
    >
      <div style={{ display: "flex", gap: "15px" }}>
        <h1 style={{ margin: 0 }}>
          Badger<span style={{ color: "red" }}>Eat</span>
        </h1>
        <img src={buckylogo} className="h-10 w-auto" />
      </div>

      <div style={{ display: "flex", gap: "20px" }}>
        <Link to="/">Search</Link>
        <Link to="/about">About</Link>
      </div>
    </div>
  );
}
