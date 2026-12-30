import React, { useState } from "react";
import {
  Box,
  Grid,
  TextField,
  Button,
  Typography,
  Paper,
  Link,
  Snackbar,
  Alert,
  CircularProgress,
  Divider,
  IconButton,
  InputAdornment,
} from "@mui/material";
import { Visibility, VisibilityOff } from "@mui/icons-material";
import { useNavigate } from "react-router-dom";
import { registerDoctor } from "../services/api";
import brainImage from "../assets/brain.jpg";

function SignUp() {
  const navigate = useNavigate();

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);

  const [formData, setFormData] = useState({
    full_name: "",
    email: "",
    specialization: "",
    license_number: "",
    phone: "",
    clinic_address: "",
    experience_years: "",
    password: "",
    confirm_password: "",
  });

  const handleChange = (e) =>
    setFormData({ ...formData, [e.target.name]: e.target.value });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      await registerDoctor({
        ...formData,
        experience_years: Number(formData.experience_years),
      });
      navigate("/login");
    } catch (err) {
      setError(err.response?.data?.detail || "Registration failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Grid container sx={{ minHeight: "100vh" }}>

      {/* LEFT SIDE */}
      <Grid
        item
        xs={12}
        md={6}
        component={Paper}
        elevation={0}
        sx={{
          backgroundColor: "#f3f4f6",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          px: { xs: 4, md: 8 },
        }}
      >
        <Box sx={{ width: "100%", maxWidth: 520 }}>

          <Typography
            variant="h4"
            sx={{ fontWeight: 700, color: "#111827", mb: 1 }}
          >
            Welcome Back 👋
          </Typography>

          <Typography sx={{ color: "#6b7280", mb: 4 }}>
            Today is a new day. It's your day. You shape it.
            <br />
            Sign in to start managing your projects.
          </Typography>

          <Box component="form" onSubmit={handleSubmit}>
            <Grid container spacing={2}>

              {[
                ["Full Name", "full_name"],
                ["Email", "email"],
                ["Specialization", "specialization"],
                ["License Number", "license_number"],
                ["Phone", "phone"],
                ["Experience Years", "experience_years"],
              ].map(([label, name]) => (
                <Grid item xs={12} sm={6} key={name}>
                  <TextField
                    fullWidth
                    margin="dense"
                    label={label}
                    name={name}
                    onChange={handleChange}
                    sx={professionalInput}
                  />
                </Grid>
              ))}

              <Grid item xs={12}>
                <TextField
                  fullWidth
                  margin="dense"
                  label="Clinic Address"
                  name="clinic_address"
                  onChange={handleChange}
                  sx={professionalInput}
                />
              </Grid>

              {/* PASSWORD */}
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  margin="dense"
                  label="Password"
                  name="password"
                  type={showPassword ? "text" : "password"}
                  onChange={handleChange}
                  sx={professionalInput}
                  InputProps={{
                    endAdornment: (
                      <InputAdornment position="end">
                        <IconButton
                          onClick={() => setShowPassword(!showPassword)}
                        >
                          {showPassword ? <VisibilityOff /> : <Visibility />}
                        </IconButton>
                      </InputAdornment>
                    ),
                  }}
                />
              </Grid>

              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  margin="dense"
                  label="Confirm Password"
                  name="confirm_password"
                  type={showConfirmPassword ? "text" : "password"}
                  onChange={handleChange}
                  sx={professionalInput}
                  InputProps={{
                    endAdornment: (
                      <InputAdornment position="end">
                        <IconButton
                          onClick={() =>
                            setShowConfirmPassword(!showConfirmPassword)
                          }
                        >
                          {showConfirmPassword ? (
                            <VisibilityOff />
                          ) : (
                            <Visibility />
                          )}
                        </IconButton>
                      </InputAdornment>
                    ),
                  }}
                />
              </Grid>

            </Grid>

            {/* BUTTON */}
            <Button
              type="submit"
              fullWidth
              disabled={loading}
              sx={{
                mt: 4,
                height: 50,
                borderRadius: "10px",
                textTransform: "none",
                fontWeight: 600,
                fontSize: "16px",
                backgroundColor: "#0f2f3f",
                boxShadow: "0 8px 24px rgba(15,47,63,0.35)",
                "&:hover": {
                  backgroundColor: "#0c2633",
                },
              }}
            >
              {loading ? (
                <CircularProgress size={22} sx={{ color: "#fff" }} />
              ) : (
                "Sign Up"
              )}
            </Button>

            <Divider sx={{ my: 3 }}>Or</Divider>

            <Typography textAlign="center" sx={{ color: "#6b7280" }}>
              Already have an account?{" "}
              <Link component="button" onClick={() => navigate("/login")}>
                Sign In
              </Link>
            </Typography>

          </Box>
        </Box>
      </Grid>

      {/* RIGHT SIDE IMAGE (WORKING VERSION) */}
      <Grid
        item
        xs={12}
        md={6}
        sx={{
          display: { xs: "none", md: "flex" },
          alignItems: "center",
          justifyContent: "center",
          backgroundColor: "#ffffff",
        }}
      >
        <Box
          component="img"
          src={brainImage}
          alt="Brain"
          sx={{
            width: "70%",
            maxWidth: 700,
          }}
        />
      </Grid>

      <Snackbar
        open={Boolean(error)}
        autoHideDuration={4000}
        onClose={() => setError("")}
      >
        <Alert severity="error">{error}</Alert>
      </Snackbar>

    </Grid>
  );
}

const professionalInput = {
  "& .MuiOutlinedInput-root": {
    borderRadius: "10px",
    backgroundColor: "#f9fafb",
    "& fieldset": { borderColor: "#e5e7eb" },
    "&.Mui-focused fieldset": { borderColor: "#0f2f3f" },
  },
};

export default SignUp;