import React, { useState } from "react";
import {
  Box,
  Grid,
  TextField,
  Button,
  Typography,
  Divider,
  Link,
  Snackbar,
  Alert,
  CircularProgress,
} from "@mui/material";
import { useNavigate } from "react-router-dom";
import { loginDoctor } from "../services/api";
import brainImage from "../assets/brain.jpg";

function SignIn() {
  const navigate = useNavigate();

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [credentials, setCredentials] = useState({
    email: "",
    password: "",
  });

  const handleChange = (e) => {
    setCredentials({
      ...credentials,
      [e.target.name]: e.target.value,
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      const response = await loginDoctor(credentials);
      localStorage.setItem("doctor_id", response.data.doctor_id);
      localStorage.setItem("doctor_email", response.data.email);
      if (response.data.doctor_name) {
        localStorage.setItem("doctor_name", response.data.doctor_name);
      }
      navigate("/dashboard");
    } catch (err) {
      setError(err.response?.data?.detail || "Login failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box sx={{ height: "100vh", display: "flex" }}>
      
      {/* LEFT SIDE */}
      <Box
        sx={{
          width: { xs: "100%", md: "40%" },
          backgroundColor: "#f3f4f6",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          px: 8,
        }}
      >
        <Box sx={{ width: "100%", maxWidth: 420 }}>

          <Typography variant="h4" fontWeight="bold" gutterBottom>
            Welcome Back 👋
          </Typography>

          <Typography variant="body2" color="text.secondary" mb={4}>
            Today is a new day. It's your day. You shape it.
            <br />
            Sign in to start managing your projects.
          </Typography>

          <Box component="form" onSubmit={handleSubmit}>

            <Typography variant="body2" mb={1}>
              Email
            </Typography>
            <TextField
              fullWidth
              name="email"
              placeholder="Example@email.com"
              value={credentials.email}
              onChange={handleChange}
              sx={{
                mb: 3,
                "& .MuiOutlinedInput-root": {
                  borderRadius: "12px",
                  backgroundColor: "#fff",
                },
              }}
              required
            />

            <Typography variant="body2" mb={1}>
              Password
            </Typography>
            <TextField
              fullWidth
              name="password"
              type="password"
              placeholder="At least 8 characters"
              value={credentials.password}
              onChange={handleChange}
              sx={{
                "& .MuiOutlinedInput-root": {
                  borderRadius: "12px",
                  backgroundColor: "#fff",
                },
              }}
              required
            />

            <Box textAlign="right" mt={1}>
              <Link href="#" underline="hover" fontSize="0.9rem">
                Forgot Password?
              </Link>
            </Box>

            <Button
              type="submit"
              fullWidth
              variant="contained"
              sx={{
                mt: 3,
                py: 1.4,
                borderRadius: "10px",
                backgroundColor: "#0f2f3f",
                textTransform: "none",
                fontWeight: "bold",
                "&:hover": {
                  backgroundColor: "#0c2532",
                },
              }}
              disabled={loading}
            >
              {loading ? (
                <CircularProgress size={22} color="inherit" />
              ) : (
                "Sign in"
              )}
            </Button>

            <Box my={3} display="flex" alignItems="center">
              <Divider sx={{ flex: 1 }} />
              <Typography mx={2} color="text.secondary">
                Or
              </Typography>
              <Divider sx={{ flex: 1 }} />
            </Box>

            <Typography textAlign="center" variant="body2">
              Don't you have an account?{" "}
              <Link href="/signup">Sign up</Link>
            </Typography>

            <Typography
              variant="caption"
              display="block"
              textAlign="center"
              mt={6}
              color="text.secondary"
            >
              © 2025 ALL RIGHTS RESERVED
            </Typography>
          </Box>
        </Box>
      </Box>

      {/* RIGHT SIDE */}
      <Box
        sx={{
          width: { xs: "0%", md: "60%" },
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
      </Box>

      <Snackbar
        open={Boolean(error)}
        autoHideDuration={4000}
        onClose={() => setError("")}
      >
        <Alert severity="error">{error}</Alert>
      </Snackbar>

    </Box>
  );
}

export default SignIn;