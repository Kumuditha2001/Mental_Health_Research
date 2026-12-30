import { useEffect, useState } from "react";
import {
  Box,
  Typography,
  Paper,
  Chip,
  Avatar,
  CircularProgress,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  TablePagination,
  IconButton,
  Tooltip,
  Card,
} from "@mui/material";
import VisibilityIcon from "@mui/icons-material/Visibility";
import PeopleIcon from "@mui/icons-material/People";
import PersonAddIcon from "@mui/icons-material/PersonAdd";
import DashboardLayout from "../components/DashboardLayout";
import axios from "axios";

const doctorId = localStorage.getItem("doctor_id");

function Users() {
  const [patients, setPatients] = useState([]);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(0);
  const rowsPerPage = 8;

  useEffect(() => {
    fetchPatients();
  }, []);

  const fetchPatients = async () => {
    try {
      const res = await axios.get(
        `http://localhost:8000/api/doctors/patients/${doctorId}`
         //`http://10.49.43.12:8000/api/doctors/patients/${doctorId}`
      );
      setPatients(res.data.patients || []);
    } catch (err) {
      console.error("Error fetching patients", err);
    } finally {
      setLoading(false);
    }
  };

  const getStatus = (sessions) => {
    return sessions > 0 ? "Active" : "New";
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
          Patients
        </Typography>
        <Typography sx={{ color: "#cbd5e1", fontSize: "1rem" }}>
          Manage and view all your patients
        </Typography>
      </Box>

      {/* Stats Card */}
      <Card
        sx={{
          background: "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
          borderRadius: "16px",
          border: "1px solid rgba(255, 255, 255, 0.1)",
          boxShadow: "0 8px 32px rgba(0, 0, 0, 0.2)",
          padding: 3,
          mb: 4,
          display: "flex",
          alignItems: "center",
          gap: 3,
        }}
      >
        <PeopleIcon sx={{ fontSize: 40, color: "white" }} />
        <Box>
          <Typography sx={{ color: "rgba(255, 255, 255, 0.7)", fontSize: "0.95rem" }}>
            Total Patients
          </Typography>
          <Typography
            variant="h4"
            sx={{
              color: "white",
              fontWeight: "bold",
              fontSize: "2.5rem",
            }}
          >
            {patients.length}
          </Typography>
        </Box>
      </Card>

      {/* Patients Table */}
      <Paper
        sx={{
          backgroundColor: "#0f172a",
          borderRadius: "16px",
          overflow: "hidden",
          border: "1px solid rgba(255, 255, 255, 0.1)",
          boxShadow: "0 8px 32px rgba(0, 0, 0, 0.2)",
        }}
      >
        {loading ? (
          <Box sx={{ display: "flex", justifyContent: "center", p: 6 }}>
            <Box sx={{ textAlign: "center" }}>
              <CircularProgress sx={{ color: "#7c3aed" }} />
              <Typography sx={{ color: "#94a3b8", mt: 2 }}>
                Loading patients...
              </Typography>
            </Box>
          </Box>
        ) : patients.length === 0 ? (
          <Box sx={{ display: "flex", justifyContent: "center", p: 6, flexDirection: "column", alignItems: "center" }}>
            <PersonAddIcon sx={{ fontSize: 48, color: "#475569", mb: 2 }} />
            <Typography sx={{ color: "#94a3b8", fontSize: "1.1rem" }}>
              No patients yet
            </Typography>
          </Box>
        ) : (
          <>
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow
                    sx={{
                      backgroundColor: "linear-gradient(90deg, #1e293b, #0f172a)",
                      borderBottom: "2px solid #334155",
                    }}
                  >
                    <TableCell
                      sx={{
                        color: "#7c3aed",
                        fontWeight: "600",
                        fontSize: "0.95rem",
                      }}
                    >
                      Patient Name
                    </TableCell>
                    <TableCell
                      sx={{
                        color: "#7c3aed",
                        fontWeight: "600",
                        fontSize: "0.95rem",
                      }}
                    >
                      Email
                    </TableCell>
                    <TableCell
                      sx={{
                        color: "#7c3aed",
                        fontWeight: "600",
                        fontSize: "0.95rem",
                      }}
                      align="center"
                    >
                      Sessions
                    </TableCell>
                    <TableCell
                      sx={{
                        color: "#7c3aed",
                        fontWeight: "600",
                        fontSize: "0.95rem",
                      }}
                      align="center"
                    >
                      Status
                    </TableCell>
                    <TableCell
                      sx={{
                        color: "#7c3aed",
                        fontWeight: "600",
                        fontSize: "0.95rem",
                      }}
                      align="center"
                    >
                      Action
                    </TableCell>
                  </TableRow>
                </TableHead>

                <TableBody>
                  {patients
                    .slice(
                      page * rowsPerPage,
                      page * rowsPerPage + rowsPerPage
                    )
                    .map((patient, index) => (
                      <TableRow
                        key={patient.patient_id || index}
                        sx={{
                          transition: "all 0.3s ease",
                          borderBottom: "1px solid #1e293b",
                          "&:hover": {
                            backgroundColor: "#1e293b",
                            borderLeftWidth: "4px",
                            borderLeftColor: "#7c3aed",
                            paddingLeft: "12px",
                          },
                          "&:last-child": {
                            borderBottom: "none",
                          },
                        }}
                      >
                        <TableCell sx={{ color: "white", padding: "16px" }}>
                          <Box
                            sx={{
                              display: "flex",
                              alignItems: "center",
                              gap: 2,
                            }}
                          >
                            <Avatar
                              sx={{
                                bgcolor: "#7c3aed",
                                fontWeight: "600",
                                fontSize: "1rem",
                              }}
                            >
                              {patient.user_name?.[0]?.toUpperCase() || "U"}
                            </Avatar>
                            <Typography sx={{ fontWeight: "500", color: "#e2e8f0" }}>
                              {patient.user_name || "Unknown Patient"}
                            </Typography>
                          </Box>
                        </TableCell>

                        <TableCell sx={{ color: "#cbd5e1", padding: "16px" }}>
                          {patient.email || "N/A"}
                        </TableCell>

                        <TableCell
                          sx={{ color: "#e2e8f0", padding: "16px", textAlign: "center", fontWeight: "600" }}
                        >
                          {patient.total_sessions}
                        </TableCell>

                        <TableCell sx={{ padding: "16px", textAlign: "center" }}>
                          <Chip
                            label={
                              patient.total_sessions > 0 ? "Active" : "New"
                            }
                            size="small"
                            color={
                              patient.total_sessions > 0
                                ? "success"
                                : "default"
                            }
                            sx={{
                              fontWeight: "600",
                              fontSize: "0.8rem",
                              borderRadius: "6px",
                            }}
                          />
                        </TableCell>

                        <TableCell sx={{ padding: "16px", textAlign: "center" }}>
                          <Tooltip title="View Patient Details" arrow>
                            <IconButton
                              sx={{
                                color: "white",
                                backgroundColor: "#7c3aed",
                                padding: "8px",
                                transition: "all 0.3s",
                                "&:hover": {
                                  backgroundColor: "#6d28d9",
                                  transform: "scale(1.1)",
                                  boxShadow: "0 4px 16px rgba(124, 58, 237, 0.4)",
                                },
                              }}
                            >
                              <VisibilityIcon sx={{ fontSize: 20 }} />
                            </IconButton>
                          </Tooltip>
                        </TableCell>
                      </TableRow>
                    ))}
                </TableBody>
              </Table>
            </TableContainer>

            <TablePagination
              component="div"
              count={patients.length}
              page={page}
              onPageChange={(e, newPage) => setPage(newPage)}
              rowsPerPage={rowsPerPage}
              rowsPerPageOptions={[8]}
              sx={{
                color: "#94a3b8",
                borderTop: "1px solid #1e293b",
                backgroundColor: "#0f172a",
                "& .MuiTablePagination-selectLabel": {
                  color: "#cbd5e1",
                },
                "& .MuiTablePagination-displayedRows": {
                  color: "#cbd5e1",
                },
              }}
            />
          </>
        )}
      </Paper>
    </DashboardLayout>
  );
}

export default Users;