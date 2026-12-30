import { Box, Typography, Button } from "@mui/material";
import { NavLink, useNavigate } from "react-router-dom";
import DashboardIcon from "@mui/icons-material/Dashboard";
import EventNoteIcon from "@mui/icons-material/EventNote";
import GroupIcon from "@mui/icons-material/Group";

const menu = [
  { text: "Dashboard", icon: <DashboardIcon />, path: "/dashboard" },
  { text: "Sessions", icon: <EventNoteIcon />, path: "/sessions" },
  { text: "Users", icon: <GroupIcon />, path: "/users" },
];

function Sidebar() {
  const navigate = useNavigate();
  const doctorName = localStorage.getItem("doctor_name");

  const handleLogout = () => {
    localStorage.clear();
    navigate("/login");
  };

  return (
    <Box
      sx={{
        width: 260,
        background: "linear-gradient(180deg,#0f172a,#020617)",
        borderRight: "1px solid #1e293b",
        padding: "30px 20px",
        display: "flex",
        flexDirection: "column",
      }}
    >
      <Typography variant="h6" sx={{ color: "white", mb: 4 }}>
        {doctorName ? `Dr. ${doctorName}` : "Health Admin"}
      </Typography>

      {menu.map((item) => (
        <NavLink
          key={item.text}
          to={item.path}
          style={{ textDecoration: "none" }}
        >
          {({ isActive }) => (
            <Box
              sx={{
                display: "flex",
                gap: 2,
                padding: "12px 16px",
                borderRadius: "12px",
                marginBottom: "10px",
                background: isActive
                  ? "linear-gradient(90deg,#7c3aed,#9333ea)"
                  : "transparent",
                color: isActive ? "white" : "#cbd5e1",
                cursor: "pointer",
                "&:hover": { backgroundColor: "#0e2140" },
              }}
            >
              {item.icon}
              {item.text}
            </Box>
          )}
        </NavLink>
      ))}

      <Box sx={{ mt: "auto" }}>
        <Button
          variant="outlined"
          color="secondary"
          fullWidth
          onClick={handleLogout}
          sx={{ borderRadius: "12px" }}
        >
          Logout
        </Button>
      </Box>
    </Box>
  );
}

export default Sidebar;