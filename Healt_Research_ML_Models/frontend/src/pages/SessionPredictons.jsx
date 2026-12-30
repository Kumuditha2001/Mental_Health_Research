import { useEffect, useState, useRef } from "react";
import {
  Box,
  Typography,
  CircularProgress,
  Card,
  Chip,
  Paper,
  Grid,
  Button,
} from "@mui/material";
import DashboardLayout from "../components/DashboardLayout";
import { useParams } from "react-router-dom";
import { getEmotionAnalysis } from "../services/api";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  LineChart,
  Line,
} from "recharts";

import html2canvas from "html2canvas";
import jsPDF from "jspdf";

function MoodPredictions() {
  const { sessionId } = useParams();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  const reportRef = useRef();

  // 🎨 Emotion Colors
  const emotionColors = {
    Anger: "#ef4444",
    Confused: "#f59e0b",
    Excited: "#ec4899",
    Fear: "#8b5cf6",
    Happy: "#22c55e",
    Sadness: "#3b82f6",
    Surprised: "#f97316",
    Thaughtful: "#14b8a6",
  };

  const emotionDescriptions = {
    Anger: "Angry, irritated, or frustrated expression",
    Confused: "Puzzled or uncertain expression",
    Excited: "Enthusiastic or energetic expression",
    Fear: "Scared or anxious expression",
    Happy: "Joyful or pleased expression",
    Sadness: "Sad or sorrowful expression",
    Surprised: "Shocked or amazed expression",
    Thaughtful: "Contemplative or pensive expression",
  };

  useEffect(() => {
    fetchEmotions();
  }, []);

  const fetchEmotions = async () => {
    try {
      const res = await getEmotionAnalysis(sessionId);
      setData(res.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  // ================= PREPARE DATA =================

  const chartData = data?.emotion_distribution
    ? Object.entries(data.emotion_distribution).map(([emotion, count]) => ({
        emotion,
        count,
      }))
    : [];

  const confidenceTrend =
    data?.predictions?.map((p, index) => ({
      index: index + 1,
      confidence: (p.confidence * 100).toFixed(2),
    })) || [];

  const intensity =
    data?.average_confidence >= 0.7
      ? "High"
      : data?.average_confidence >= 0.4
      ? "Medium"
      : "Low";

  // ================= EXPORT TO PDF =================

  const exportToPDF = async () => {
    const canvas = await html2canvas(reportRef.current);
    const imgData = canvas.toDataURL("image/png");
    const pdf = new jsPDF("p", "mm", "a4");
    const width = pdf.internal.pageSize.getWidth();
    const height = (canvas.height * width) / canvas.width;
    pdf.addImage(imgData, "PNG", 0, 0, width, height);
    pdf.save(`Emotion_Report_${sessionId}.pdf`);
  };

  // ================= UI =================

  return (
    <DashboardLayout>
      <Box ref={reportRef}>
        <Box sx={{ mb: 4 }}>
          <Typography variant="h4" sx={{ color: "white", fontWeight: "bold" }}>
            Mood Prediction Analysis
          </Typography>
          <Typography sx={{ color: "#94a3b8" }}>
            Session ID: {sessionId}
          </Typography>
        </Box>

        {loading ? (
          <CircularProgress sx={{ color: "#7c3aed" }} />
        ) : !data ? (
          <Typography sx={{ color: "#94a3b8" }}>
            No data available.
          </Typography>
        ) : (
          <>
            {/* SUMMARY */}
            <Grid container spacing={3} mb={4}>
              <Grid item xs={12} md={3}>
                <Card sx={{ p: 3, backgroundColor: "#1e293b", color: "white" }}>
                  <Typography>Total Detections</Typography>
                  <Typography variant="h4">
                    {data.total_predictions}
                  </Typography>
                </Card>
              </Grid>

              <Grid item xs={12} md={3}>
                <Card sx={{ p: 3, backgroundColor: "#1e293b", color: "white" }}>
                  <Typography>Dominant Emotion</Typography>
                  <Typography
                    variant="h4"
                    sx={{
                      color: emotionColors[data.dominant_emotion],
                    }}
                  >
                    {data.dominant_emotion}
                  </Typography>
                </Card>
              </Grid>

              <Grid item xs={12} md={3}>
                <Card sx={{ p: 3, backgroundColor: "#1e293b", color: "white" }}>
                  <Typography>Average Confidence</Typography>
                  <Typography variant="h4">
                    {(data.average_confidence * 100).toFixed(1)}%
                  </Typography>
                </Card>
              </Grid>

              <Grid item xs={12} md={3}>
                <Card sx={{ p: 3, backgroundColor: "#1e293b", color: "white" }}>
                  <Typography>Emotion Intensity</Typography>
                  <Typography variant="h4">{intensity}</Typography>
                </Card>
              </Grid>
            </Grid>

            {/* BAR CHART */}
            <Card sx={{ p: 3, mb: 4, backgroundColor: "#152848" }}>
              <Typography sx={{ color: "white", mb: 2 }}>
                Emotion Comparison
              </Typography>

              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={chartData}>
                  <CartesianGrid stroke="#334155" />
                  <XAxis dataKey="emotion" stroke="#cbd5e1" />
                  <YAxis stroke="#cbd5e1" />
                  <Tooltip />
                  <Bar dataKey="count">
                    {chartData.map((entry, index) => (
                      <Cell
                        key={index}
                        fill={emotionColors[entry.emotion] || "#8884d8"}
                      />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </Card>

            {/* PIE CHART */}
            <Card sx={{ p: 3, mb: 4, backgroundColor: "#152848" }}>
              <Typography sx={{ color: "white", mb: 2 }}>
                Emotion Distribution (Pie)
              </Typography>

              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={chartData}
                    dataKey="count"
                    nameKey="emotion"
                    outerRadius={100}
                    label
                  >
                    {chartData.map((entry, index) => (
                      <Cell
                        key={index}
                        fill={emotionColors[entry.emotion] || "#8884d8"}
                      />
                    ))}
                  </Pie>
                </PieChart>
              </ResponsiveContainer>
            </Card>

            {/* CONFIDENCE TREND */}
            <Card sx={{ p: 3, mb: 4, backgroundColor: "#152848" }}>
              <Typography sx={{ color: "white", mb: 2 }}>
                Confidence Trend Over Time
              </Typography>

              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={confidenceTrend}>
                  <CartesianGrid stroke="#334155" />
                  <XAxis dataKey="index" stroke="#cbd5e1" />
                  <YAxis stroke="#cbd5e1" />
                  <Tooltip />
                  <Line type="monotone" dataKey="confidence" />
                </LineChart>
              </ResponsiveContainer>
            </Card>
          </>
        )}
      </Box>

      {/* EXPORT BUTTON */}
      <Box textAlign="right" mt={3}>
        <Button
          variant="contained"
          sx={{ backgroundColor: "#7c3aed" }}
          onClick={exportToPDF}
        >
          Export to PDF
        </Button>
      </Box>
    </DashboardLayout>
  );
}

export default MoodPredictions;