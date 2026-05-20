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
import { AnimatePresence, motion } from "framer-motion";
import { Analytics } from "@vercel/analytics/react";

import "./App.css";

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
          <div className={"flex-side"} style={{ height: "100%", gap: "0px" }}>
            {/* Left side of the screen, where the header goes */}
            <div
              id={"header"}
              className={"flex-down"}
              style={{
                flex: 1,
                textAlign: "left",
                padding: "2rem",
                backgroundColor: "",
                border: "5px solid",
                borderRadius: "20px",
                height: "100%",
              }}
            >
              <p>hullo</p>
            </div>
            {/* Right side of screen, where most of the content goes */}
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
                className={"flex-side"}
                id={"navbar"}
                style={{
                  paddingBottom: "20px",
                  paddingTop: "1.5rem",
                  paddingLeft: "2rem",
                }}
              >
                <Link to="/">Search</Link>
                <Link to="/about">About</Link>
              </div>

              {/* Displays designated pages */}
              <div
                style={{
                  border: "5px dotted",
                  borderRadius: "1rem",
                  paddingLeft: "2rem",
                  paddingBottom: "2rem",
                  paddingRight: "2rem",
                  minHeight: "90.5%",
                  overflow: "hidden",
                }}
              >
                <AnimatedRoutes />
              </div>
            </div>
          </div>
        </BrowserRouter>
      </div>
    </div>
  );
}
