import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import { Container, AppBar, Toolbar, Typography, Box } from '@mui/material';

// Import components (to be created)
import HomePage from './components/HomePage';
import FaceVerification from './components/FaceVerification';
import ImageUpload from './components/ImageUpload';
import ScanResults from './components/ScanResults';
import Dashboard from './components/Dashboard';
import Reports from './components/Reports';

// Create dark theme for hackathon aesthetic
const theme = createTheme({
  palette: {
    mode: 'dark',
    primary: {
      main: '#00bcd4', // Cyan
    },
    secondary: {
      main: '#ff5722', // Deep orange for alerts
    },
    background: {
      default: '#0a0a0a',
      paper: '#1a1a1a',
    },
  },
  typography: {
    fontFamily: '"Roboto Mono", "Roboto", "Helvetica", "Arial", sans-serif',
    h4: {
      fontWeight: 600,
      color: '#00bcd4',
    },
  },
});

function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Router>
        <Box sx={{ flexGrow: 1 }}>
          <AppBar position="static" sx={{ backgroundColor: '#1a1a1a' }}>
            <Toolbar>
              <Typography variant="h6" component="div" sx={{ flexGrow: 1, fontFamily: 'Roboto Mono' }}>
                🔍 Image Leak Detector
              </Typography>
              <Typography variant="body2" sx={{ color: 'rgba(255,255,255,0.7)' }}>
                Hackathon MVP v1.0
              </Typography>
            </Toolbar>
          </AppBar>
          
          <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
            <Routes>
              <Route path="/" element={<HomePage />} />
              <Route path="/verify" element={<FaceVerification />} />
              <Route path="/upload" element={<ImageUpload />} />
              <Route path="/dashboard" element={<Dashboard />} />
              <Route path="/scan-results/:scanId" element={<ScanResults />} />
              <Route path="/reports" element={<Reports />} />
            </Routes>
          </Container>
        </Box>
      </Router>
    </ThemeProvider>
  );
}

export default App;