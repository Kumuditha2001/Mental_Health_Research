import { useEffect, useState } from "react";
import { Box, Typography, Paper, CircularProgress, Card, CardContent } from "@mui/material";
import DashboardLayout from "../components/DashboardLayout";
import { getSessionStats } from "../services/api";
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  CartesianGrid,
  ResponsiveContainer,
} from "recharts";
import TrendingUpIcon from "@mui/icons-material/TrendingUp";
import HourglassBottomIcon from "@mui/icons-material/HourglassBottom";
import CheckCircleIcon from "@mui/icons-material/CheckCircle";
import dayjs from "dayjs";

function Dashboard() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  const doctorId = localStorage.getItem("doctor_id");

  useEffect(() => {
    if (!doctorId) {
      console.error("Doctor ID not found in localStorage");
      setLoading(false);
      return;
    }

    fetchStats();
  }, [doctorId]);

  const fetchStats = async () => {
    try {
      const res = await getSessionStats(doctorId);
      console.log("stats response:", res.data);
      setStats(res.data);
    } catch (error) {
      console.error("Error fetching stats:", error.response?.data || error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <DashboardLayout>
        <Box display="flex" justifyContent="center" mt={10}>
          <CircularProgress />
        </Box>
      </DashboardLayout>
    );
  }

  if (!stats) {
    return (
      <DashboardLayout>
        <Typography color="white">
          Unable to load dashboard data.
        </Typography>
      </DashboardLayout>
    );
  }

  const chartData = [
    { name: "Total", value: stats.total_sessions, pending: stats.pending_sessions, completed: stats.completed_sessions },
    { name: "Pending", value: stats.pending_sessions },
    { name: "Completed", value: stats.completed_sessions },
  ];

  // compute revenue data
  const RATE = 2000; // LKR per session
  const revenuePerDay = {};
  const revenuePerMonth = {};

  if (Array.isArray(stats.session_details) && stats.session_details.length > 0) {
    stats.session_details.forEach((s) => {
      if (s.status === "completed") {
        const dateStr = s.session_date || s.sessionDate || null;
        if (dateStr) {
          const d = dayjs(dateStr);
          const dayKey = d.format("YYYY-MM-DD");
          revenuePerDay[dayKey] = (revenuePerDay[dayKey] || 0) + RATE;
          const mKey = d.format("YYYY-MM");
          revenuePerMonth[mKey] = (revenuePerMonth[mKey] || 0) + RATE;
        }
      }
    });
  }

  // if no detailed dates available, fallback to total completed sessions
  if (Object.keys(revenuePerDay).length === 0) {
    const totalRev = stats.completed_sessions * RATE;
    const today = dayjs().format("YYYY-MM-DD");
    revenuePerDay[today] = totalRev;
    revenuePerMonth[dayjs().format("YYYY-MM")] = totalRev;
  }

  const dailyRevenueData = Object.entries(revenuePerDay)
    .sort((a,b)=>a[0].localeCompare(b[0]))
    .map(([date, val]) => ({ date, revenue: val }));
  const monthlyRevenueData = Object.entries(revenuePerMonth)
    .sort((a,b)=>a[0].localeCompare(b[0]))
    .map(([month, val]) => ({ month, revenue: val }));

  // merge into single chart dataset
  const revenueChartMap = {};
  dailyRevenueData.forEach(({date,revenue})=>{
    revenueChartMap[date] = revenueChartMap[date] || { period: date, daily: 0, monthly: 0 };
    revenueChartMap[date].daily = revenue;
  });
  monthlyRevenueData.forEach(({month,revenue})=>{
    const key = month; // use yyyy-mm label
    revenueChartMap[key] = revenueChartMap[key] || { period: key, daily: 0, monthly: 0 };
    revenueChartMap[key].monthly = revenue;
  });
  const revenueChartData = Object.values(revenueChartMap)
    .sort((a,b)=>a.period.localeCompare(b.period));

  const statCards = [
    {
      title: "Total Sessions",
      value: stats.total_sessions,
      icon: <TrendingUpIcon sx={{ fontSize: 40, color: "#7c3aed" }} />,
      color: "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
    },
    {
      title: "Pending Sessions",
      value: stats.pending_sessions,
      icon: <HourglassBottomIcon sx={{ fontSize: 40, color: "#f59e0b" }} />,
      color: "linear-gradient(135deg, #f093fb 0%, #f5576c 100%)",
    },
    {
      title: "Completed Sessions",
      value: stats.completed_sessions,
      icon: <CheckCircleIcon sx={{ fontSize: 40, color: "#10b981" }} />,
      color: "linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)",
    },
  ];

  return (
    <DashboardLayout>
      {/* Header */}
      <Box sx={{ mb: 5 }}>
        <Typography
          variant="h3"
          sx={{
            color: "white",
            fontWeight: "bold",
            mb: 1,
            background: "linear-gradient(90deg, #7c3aed, #9333ea)",
            WebkitBackgroundClip: "text",
            WebkitTextFillColor: "transparent",
          }}
        >
          Dashboard
        </Typography>
        <Typography sx={{ color: "#cbd5e1", fontSize: "1rem" }}>
          Welcome back! Here's your sessions overview.
        </Typography>
      </Box>

      {/* Stat Cards */}
      <Box sx={{ display: "grid", gridTemplateColumns: { xs: "1fr", md: "repeat(3, 1fr)" }, gap: 3, mb: 5 }}>
        {statCards.map((card, index) => (
          <Card
            key={index}
            sx={{
              background: card.color,
              borderRadius: "16px",
              border: "1px solid rgba(255, 255, 255, 0.1)",
              boxShadow: "0 8px 32px rgba(0, 0, 0, 0.2)",
              transition: "transform 0.3s, box-shadow 0.3s",
              "&:hover": {
                transform: "translateY(-5px)",
                boxShadow: "0 12px 40px rgba(124, 58, 237, 0.3)",
              },
            }}
          >
            <CardContent>
              <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
                <Box>
                  <Typography sx={{ color: "rgba(255, 255, 255, 0.7)", fontSize: "0.95rem", mb: 1 }}>
                    {card.title}
                  </Typography>
                  <Typography
                    variant="h3"
                    sx={{
                      color: "white",
                      fontWeight: "bold",
                      fontSize: "2.5rem",
                    }}
                  >
                    {card.value}
                  </Typography>
                </Box>
                <Box>{card.icon}</Box>
              </Box>
            </CardContent>
          </Card>
        ))}
      </Box>

      {/* Charts Section */}
      <Box sx={{ display: "grid", gridTemplateColumns: { xs: "1fr", lg: "repeat(2, 1fr)" }, gap: 3 }}>
        {/* Bar Chart */}
        <Paper
          sx={{
            backgroundColor: "#152848",
            padding: 3,
            borderRadius: "16px",
            border: "1px solid rgba(255, 255, 255, 0.1)",
            boxShadow: "0 8px 32px rgba(0, 0, 0, 0.2)",
          }}
        >
          <Typography sx={{ color: "white", mb: 3, fontWeight: "600", fontSize: "1.1rem" }}>
            Sessions by Category
          </Typography>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey="name" stroke="#94a3b8" />
              <YAxis stroke="#94a3b8" />
              <Tooltip
                contentStyle={{
                  backgroundColor: "#1e293b",
                  border: "1px solid #475569",
                  borderRadius: "8px",
                }}
                labelStyle={{ color: "white" }}
              />
              <Bar dataKey="value" fill="#7c3aed" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </Paper>

        {/* Line Chart */}
        <Paper
          sx={{
            backgroundColor: "#152848",
            padding: 3,
            borderRadius: "16px",
            border: "1px solid rgba(255, 255, 255, 0.1)",
            boxShadow: "0 8px 32px rgba(0, 0, 0, 0.2)",
          }}
        >
          <Typography sx={{ color: "white", mb: 3, fontWeight: "600", fontSize: "1.1rem" }}>
            Sessions Trend
          </Typography>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey="name" stroke="#94a3b8" />
              <YAxis stroke="#94a3b8" />
              <Tooltip
                contentStyle={{
                  backgroundColor: "#1e293b",
                  border: "1px solid #475569",
                  borderRadius: "8px",
                }}
                labelStyle={{ color: "white" }}
              />
              <Legend wrapperStyle={{ color: "white" }} />
              <Line
                type="monotone"
                dataKey="value"
                stroke="#7c3aed"
                strokeWidth={3}
                dot={{ fill: "#7c3aed", r: 5 }}
                activeDot={{ r: 7 }}
              />
            </LineChart>
          </ResponsiveContainer>
        </Paper>
      </Box>

      {/* Revenue Charts Section (combined daily + monthly) */}
      <Box sx={{ mt: 5 }}>
        <Paper
          sx={{
            backgroundColor: "#152848",
            padding: 3,
            borderRadius: "16px",
            border: "1px solid rgba(255, 255, 255, 0.1)",
            boxShadow: "0 8px 32px rgba(0, 0, 0, 0.2)",
          }}
        >
          <Typography sx={{ color: "white", mb: 3, fontWeight: "600", fontSize: "1.1rem" }}>
            Revenue Overview (LKR)
          </Typography>
          <ResponsiveContainer width="100%" height={350}>
            <AreaChart data={revenueChartData} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
              <defs>
                <linearGradient id="colorDaily" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#10b981" stopOpacity={0.8}/>
                  <stop offset="95%" stopColor="#10b981" stopOpacity={0}/>
                </linearGradient>
                <linearGradient id="colorMonthly" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#f59e0b" stopOpacity={0.8}/>
                  <stop offset="95%" stopColor="#f59e0b" stopOpacity={0}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey="period" stroke="#94a3b8" />
              <YAxis stroke="#94a3b8" />
              <Tooltip
                contentStyle={{
                  backgroundColor: "#1e293b",
                  border: "1px solid #475569",
                  borderRadius: "8px",
                }}
                labelStyle={{ color: "white" }}
              />
              <Legend wrapperStyle={{ color: "white" }} />
              <Area
                type="monotone"
                dataKey="daily"
                name="Daily"
                stroke="#10b981"
                fillOpacity={1}
                fill="url(#colorDaily)"
                activeDot={{ r: 6 }}
              />
              <Area
                type="monotone"
                dataKey="monthly"
                name="Monthly"
                stroke="#f59e0b"
                fillOpacity={1}
                fill="url(#colorMonthly)"
                activeDot={{ r: 6 }}
              />
            </AreaChart>
          </ResponsiveContainer>
        </Paper>
      </Box>
    </DashboardLayout>
  );
}

export default Dashboard;