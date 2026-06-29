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

import Navbar from "./components/Navbar.jsx";

import bgPattern from "./assets/backgroundpattern.jpg";

import "./App.css";

/*
  Color Palette
  #4A4A4A
  #F7F7F8
  #1F1F1F
  #9B0000

  BadgerRed: #C5050C
  BadgerWhite: #FFFFFF


*/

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
            <Navbar />

            {/* Displays designated pages */}
            <div
              style={{
                paddingTop: "1rem",
                paddingLeft: "2rem",
                paddingBottom: "2rem",
                paddingRight: "2rem",
                minHeight: "85%",
                overflow: "hidden",
                backgroundColor: "#C5050C",
                backgroundImage: `url(${bgPattern})`,
                backgroundRepeat: "repeat",
                backgroundSize: "150px 150px",
                backgroundBlendMode: "multiply",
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
