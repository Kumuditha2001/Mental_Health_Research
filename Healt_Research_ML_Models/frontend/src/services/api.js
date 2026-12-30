import axios from "axios";

const API = axios.create({
  baseURL: "http://10.78.205.12:8000/api/doctors",
  headers: {
    "Content-Type": "application/json",
  },
});

const EMOTION_API = axios.create({
  baseURL: "http://10.78.205.12:8000/api/emotion",
  headers: {
    "Content-Type": "application/json",
  },
});

export const registerDoctor = (data) =>
  API.post("/doctor/register", data);

export const loginDoctor = (data) =>
  API.post("/doctor/login", data);

export const getSessionStats = (doctorId) =>
  API.get(`/stats/sessions/${doctorId}`);

export const getPatients = (doctorId) =>
  API.get(`/patients/${doctorId}`);

export const getRealtimePredictions = (doctorId) =>
  API.get(`/realtime-predictions/${doctorId}`);

export const getSessions = (doctorId) =>
  API.get(`/sessions/${doctorId}`);

export const getEmotionAnalysis = (sessionId) =>
  EMOTION_API.get(`/${sessionId}/predictions`);

export default API;