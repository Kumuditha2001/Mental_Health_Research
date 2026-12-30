import { useEffect, useState } from "react";
import {
  Box,
  Typography,
  Paper,
  Chip,
  CircularProgress,
  IconButton,
  Tooltip,
  Card,
  TextField,
} from "@mui/material";
import DashboardLayout from "../components/DashboardLayout";
import { getSessions } from "../services/api";
import { LocalizationProvider, DatePicker } from "@mui/x-date-pickers";
import { AdapterDayjs } from "@mui/x-date-pickers/AdapterDayjs";
import VideoCallIcon from "@mui/icons-material/VideoCall";
import FilterListIcon from "@mui/icons-material/FilterList";
import CalendarTodayIcon from "@mui/icons-material/CalendarToday";
import dayjs from "dayjs";
import { useNavigate } from "react-router-dom";
import PsychologyIcon from "@mui/icons-material/Psychology";

function Sessions() {
  const [sessions, setSessions] = useState([]);
  const [filteredSessions, setFilteredSessions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedMonth, setSelectedMonth] = useState(dayjs());

  const doctorId = localStorage.getItem("doctor_id");
  const navigate = useNavigate();

  useEffect(() => {
    if (!doctorId) {
      console.error("Doctor ID not found");
      setLoading(false);
      return;
    }

    fetchSessions();
  }, [doctorId]);

  useEffect(() => {
    filterByMonth();
  }, [selectedMonth, sessions]);

  const fetchSessions = async () => {
    try {
      const res = await getSessions(doctorId);
      console.log("Sessions Response:", res.data);
      // ✅ Safe handling
      if (res?.data?.sessions) {
        setSessions(res.data.sessions);
      } else {
        setSessions([]);
      }
    } catch (err) {
      console.error("Error fetching sessions:", err.response?.data || err);
    } finally {
      setLoading(false);
    }
  };

  const filterByMonth = () => {
    const month = selectedMonth.month();
    const year = selectedMonth.year();

    const filtered = sessions.filter((s) => {
      if (!s.session_date) return false;
      const date = dayjs(s.session_date);
      return date.month() === month && date.year() === year;
    });

    setFilteredSessions(filtered);
  };

  const getStatusColor = (status) => {
    if (status === "completed") return "success";
    if (status === "pending") return "warning";
    if (status === "cancelled") return "error";
    return "default";
  };

  const handleJoin = (session) => {
  navigate(`/video-call/${session.session_id || session._id}`, {
    state: {
      sessionId: session.session_id || session._id,
      patientId: session.user_id,   // make sure backend sends this
      patientName: session.user_name
    }
  });
};
  const handleMoodPrediction = (sessionId) => {
  navigate(`/mood-predictions/${sessionId}`);
};

  return (
    <DashboardLayout>
      {/* Header Section */}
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
          Sessions
        </Typography>
        <Typography sx={{ color: "#cbd5e1", fontSize: "1rem" }}>
          Manage and monitor all patient sessions
        </Typography>
      </Box>

      {/* Filter Section */}
      <Card
        sx={{
          backgroundColor: "#152848",
          padding: 3,
          borderRadius: "16px",
          border: "1px solid rgba(255, 255, 255, 0.1)",
          boxShadow: "0 8px 32px rgba(0, 0, 0, 0.2)",
          mb: 4,
          display: "flex",
          alignItems: "center",
          gap: 2,
        }}
      >
        <FilterListIcon sx={{ color: "#7c3aed", fontSize: 28 }} />
        <Typography sx={{ color: "#cbd5e1", fontWeight: "500" }}>
          Filter by Month:
        </Typography>
        <Box sx={{ ml: "auto" }}>
          <LocalizationProvider dateAdapter={AdapterDayjs}>
            <DatePicker
              views={["year", "month"]}
              label="Select Month"
              value={selectedMonth}
              onChange={(newValue) => setSelectedMonth(newValue)}
              slotProps={{
                textField: {
                  sx: {
                    "& .MuiOutlinedInput-root": {
                      color: "white",
                      borderRadius: "8px",
                    },
                    "& .MuiOutlinedInput-notchedOutline": {
                      borderColor: "#334155",
                    },
                    "& .MuiInputBase-input::placeholder": {
                      color: "#94a3b8",
                      opacity: 1,
                    },
                  },
                },
              }}
            />
          </LocalizationProvider>
        </Box>
      </Card>

      {/* Sessions Table */}
      <Paper
        sx={{
          backgroundColor: "#0f172a",
          borderRadius: "16px",
          overflow: "hidden",
          border: "1px solid rgba(255, 255, 255, 0.1)",
          boxShadow: "0 8px 32px rgba(0, 0, 0, 0.2)",
        }}
      >
        {/* Table Header */}
        <Box
          sx={{
            display: "grid",
            gridTemplateColumns: "1fr 2fr 1.5fr 1fr 1fr 1fr",
            padding: "20px 24px",
            backgroundColor: "linear-gradient(90deg, #1e293b, #0f172a)",
            borderBottom: "2px solid #334155",
            color: "#cbd5e1",
            fontWeight: "600",
            fontSize: "0.95rem",
          }}
        >
          <Typography sx={{ color: "#7c3aed", fontWeight: "600" }}>
            Session ID
          </Typography>
          <Typography sx={{ color: "#7c3aed", fontWeight: "600" }}>
            Patient
          </Typography>
          <Typography sx={{ color: "#7c3aed", fontWeight: "600" }}>
            Date
          </Typography>
          <Typography sx={{ color: "#7c3aed", fontWeight: "600" }}>
            Time
          </Typography>
          <Typography sx={{ color: "#7c3aed", fontWeight: "600" }}>
            Status
          </Typography>
          <Typography sx={{ color: "#7c3aed", fontWeight: "600" }}>
            Action
          </Typography>
        </Box>

        {/* Table Body */}
        {loading ? (
          <Box p={6} textAlign="center">
            <CircularProgress sx={{ color: "#7c3aed" }} />
            <Typography sx={{ color: "#94a3b8", mt: 2 }}>
              Loading sessions...
            </Typography>
          </Box>
        ) : filteredSessions.length === 0 ? (
          <Box p={6} textAlign="center">
            <CalendarTodayIcon
              sx={{ fontSize: 48, color: "#475569", mb: 2 }}
            />
            <Typography sx={{ color: "#94a3b8", fontSize: "1.1rem" }}>
              No sessions found for this month
            </Typography>
          </Box>
        ) : (
          filteredSessions.map((s, index) => {
            // Debug: log session object to see what fields are available
            console.log("Session object:", s);
            const sessionId = s.session_id || s._id || "Unknown";
            return (
            <Box
              key={sessionId}
              sx={{
                display: "grid",
                gridTemplateColumns: "1fr 2fr 1.5fr 1fr 1fr 1fr",
                padding: "18px 24px",
                alignItems: "center",
                borderBottom: "1px solid #1e293b",
                color: "white",
                transition: "all 0.3s ease",
                "&:hover": {
                  backgroundColor: "#1e293b",
                  borderLeftWidth: "4px",
                  borderLeftColor: "#7c3aed",
                  paddingLeft: "20px",
                },
                "&:last-child": {
                  borderBottom: "none",
                },
              }}
            >
              <Typography
                sx={{
                  fontWeight: "600",
                  color: "#7c3aed",
                  fontSize: "0.95rem",
                }}
              >
                # {typeof sessionId === "string" ? sessionId.substring(0, 8) : sessionId}...
              </Typography>

              <Typography sx={{ color: "#e2e8f0", fontSize: "0.95rem" }}>
                {s.user_name || "Unknown Patient"}
              </Typography>

              <Typography sx={{ color: "#cbd5e1", fontSize: "0.95rem" }}>
                {s.session_date
                  ? dayjs(s.session_date).format("MMM DD, YYYY")
                  : "-"}
              </Typography>

              <Typography sx={{ color: "#cbd5e1", fontSize: "0.95rem" }}>
                {s.session_date
                  ? dayjs(s.session_date).format("hh:mm A")
                  : "-"}
              </Typography>

              <Box>
                <Chip
                  label={s.status?.charAt(0).toUpperCase() + s.status?.slice(1)}
                  color={getStatusColor(s.status)}
                  size="small"
                  sx={{
                    fontWeight: "600",
                    fontSize: "0.8rem",
                    borderRadius: "6px",
                  }}
                />
              </Box>

              <Box sx={{ display: "flex", gap: 1 }}>
  {/* Join Video Call Button */}
 <Tooltip
  title={s.status === "pending" ? "Join Video Call" : "Session not active"}
  arrow
>
  <span>
    <IconButton
      disabled={s.status !== "pending"}
      onClick={() => handleJoin(s)}
      sx={{
        padding: "8px",
        transition: "all 0.3s",

        // ENABLED STYLE
        ...(s.status === "pending" && {
          backgroundColor: "#7c3aed",
          color: "white",
          "&:hover": {
            backgroundColor: "#6d28d9",
            transform: "scale(1.1)",
            boxShadow: "0 4px 16px rgba(124, 58, 237, 0.4)",
          },
        }),

        // DISABLED STYLE
        ...(s.status !== "pending" && {
          backgroundColor: "#1e293b",
          color: "#94a3b8",          // 👈 force visible icon color
          border: "1px solid #334155",
          cursor: "not-allowed",
          opacity: 1,                // 👈 override default fade
          "&.Mui-disabled": {
            color: "#94a3b8",        // 👈 important override
          },
        }),
      }}
    >
      <VideoCallIcon
        sx={{
          fontSize: 20,
          color: s.status !== "pending" ? "#94a3b8" : "white", // 👈 force icon color
        }}
      />
    </IconButton>
  </span>
</Tooltip>
  {/* Mood Prediction Button */}
  <Tooltip
  title={
    s.status === "pending"
      ? "Mood prediction available after session completion"
      : "View Mood Predictions"
  }
  arrow
>
  <span>
    <IconButton
      disabled={s.status === "pending"}
      onClick={() => handleMoodPrediction(sessionId)}
      sx={{
        padding: "8px",
        transition: "all 0.3s",

        // ENABLED STYLE (completed / cancelled)
        ...(s.status !== "pending" && {
          backgroundColor: "#0ea5e9",
          color: "white",
          "&:hover": {
            backgroundColor: "#0284c7",
            transform: "scale(1.1)",
            boxShadow: "0 4px 16px rgba(14, 165, 233, 0.4)",
          },
        }),

        // DISABLED STYLE (pending)
        ...(s.status === "pending" && {
          backgroundColor: "#1e293b",
          color: "#94a3b8",
          border: "1px solid #334155",
          cursor: "not-allowed",
          opacity: 1,
          "&.Mui-disabled": {
            color: "#94a3b8",
          },
        }),
      }}
    >
      <PsychologyIcon
        sx={{
          fontSize: 20,
          color: s.status === "pending" ? "#94a3b8" : "white",
        }}
      />
    </IconButton>
  </span>
</Tooltip>
</Box>
            </Box>
            );
          })
        )}
      </Paper>

      {/* Footer Info */}
      {filteredSessions.length > 0 && (
        <Box sx={{ mt: 3 }}>
          <Typography sx={{ color: "#94a3b8", fontSize: "0.9rem" }}>
            Showing {filteredSessions.length} session
            {filteredSessions.length > 1 ? "s" : ""}
          </Typography>
        </Box>
      )}
    </DashboardLayout>
  );
}

export default Sessions;