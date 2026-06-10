import { useState } from "react";
import {
  BrowserRouter,
  Routes,
  Route,
  Link,
  useLocation,
} from "react-router-dom";
import About from "./pages/About.jsx";
import Search from "./pages/Search.jsx";
import Map from "./components/Map.jsx";
import { AnimatePresence, motion } from "framer-motion";
import { Analytics } from "@vercel/analytics/react";
import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";
import "leaflet/dist/leaflet.css";

import "./App.css";
import buckylogo from "./assets/buckylogo.png";

function AnimatedRoutes() {
  const location = useLocation();

  return (
    <AnimatePresence mode="wait">
      <Routes location={location} key={location.pathname}>
        <Route path="/about" element={<About />} />
        <Route path="/" element={<Search />} />
      </Routes>
    </AnimatePresence>
  );
}

export default function App() {
  return (
    <div>
      <Analytics />
      <div style={{ height: "100vh", overflow: "hidden" }}>
        <BrowserRouter>
          {/* Main div holding all content */}
          <div
            id="content"
            style={{
              flex: 3,
              overflowY: "scroll",
              height: "100vh",
            }}
          >
            {/* Navbar */}
            <div
              id="navbar"
              style={{
                display: "flex",
                flexDirection: "row",
                alignItems: "center",
                justifyContent: "space-between",
                padding: "1.5rem 4rem",
                border: "none red",
                borderBottomStyle: 'solid',
              }}
            >
              <div style={{ display: "flex", gap: "15px" }}>
                <h1 style={{ margin: 0 }}>Badger<span style={{color: 'red'}}>Eat</span></h1>
                <img src={buckylogo} className="h-10 w-auto" />
              </div>

              <div style={{ display: "flex", gap: "20px" }}>
                <Link to="/">Search</Link>
                <Link to="/about">About</Link>
              </div>
            </div>

            {/* Displays designated pages */}
            <div
              style={{
                paddingTop: '1rem',
                paddingLeft: "2rem",
                paddingBottom: "2rem",
                paddingRight: "2rem",
                minHeight: "85%",
                overflow: "hidden",
              }}
            >
              <AnimatedRoutes />
            </div>
          </div>
        </BrowserRouter>
      </div>
    </div>
  );
}
