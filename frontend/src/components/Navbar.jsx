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

import navbarPattern from "../assets/navbarpattern.jpg";

export default function Navbar() {
  return (
    <div
      id="navbar"
      style={{
        position: "relative",
        display: "flex",
        flexDirection: "row",
        alignItems: "center",
        justifyContent: "space-between",
        padding: "1.5rem 4rem",
        backgroundColor: "#F7F7FF",
        border: "8px #1F1F1F",
        borderBottomStyle: "solid",
        overflow: "hidden",
      }}
    >
      <div
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          backgroundImage: `url(${navbarPattern})`,
          backgroundRepeat: "repeat",
          backgroundSize: "500px 300px",
          opacity: 0.2,
          zIndex: 0,
        }}
      />

      <div
        style={{
          display: "flex",
          gap: "15px",
          alignItems: "center",
          position: "relative",
          zIndex: 1,
        }}
      >
        <h1 className="select-none" style={{ margin: 0, color: "#000" }}>
          Badger<span style={{ color: "#C5050C" }}>Eat</span>
        </h1>
        <img src={buckylogo} className="h-11 w-auto" />
      </div>

      <div
        style={{
          display: "flex",
          gap: "20px",
          position: "relative",
          zIndex: 1,
        }}
      >
        <Link className="nav-link" to="/">
          Search
        </Link>
        <Link className="nav-link" to="/about">
          About
        </Link>
      </div>
    </div>
  );
}
