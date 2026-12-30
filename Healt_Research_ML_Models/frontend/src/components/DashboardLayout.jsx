import { Box } from "@mui/material";
import Sidebar from "./Sidebar";

function DashboardLayout({ children }) {
  return (
    <Box
      sx={{
        display: "flex",
        height: "100vh",
        backgroundColor: "#07142f",
      }}
    >
      <Sidebar />

      <Box
        sx={{
          flex: 1,
          padding: "40px",
          overflowY: "auto",
        }}
      >
        {children}
      </Box>
    </Box>
  );
}

export default DashboardLayout;