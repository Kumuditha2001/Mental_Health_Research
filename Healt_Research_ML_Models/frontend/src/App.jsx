import React, { useState, useRef, useEffect } from 'react';
import './App.css';
import VideoCall from './components/VideoCall';
import { Routes, Route } from "react-router-dom";
import SignIn from "./pages/SignIn";
import SignUp from "./pages/SignUp";
import Dashboard from "./pages/Dashboard";
import Sessions from "./pages/Sessions";
import Users from "./pages/Users";
import MoodPredictions from "./pages/SessionPredictons";
import Controls from './components/Controls';

function App() {
  return (

    <Routes>
      <Route path="/" element={<SignIn />} />
      <Route path="/login" element={<SignIn />} />
      <Route path="/signup" element={<SignUp />} />
      <Route path="/dashboard" element={<Dashboard />} />
      <Route path="/sessions" element={<Sessions />} />
      <Route path="/users" element={<Users />} />
      <Route path="/video-call/:session_id" element={<VideoCall />} />
      <Route path="/mood-predictions/:sessionId" element={<MoodPredictions />} />
    </Routes>
      
      
     
      
    

  );
}

export default App;
