import React from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  Box, 
  Typography, 
  Button, 
  Card, 
  CardContent, 
  Grid, 
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Chip
} from '@mui/material';
import {
  Security,
  Search,
  Report,
  MonitorHeart,
  Face,
  Upload,
  Visibility,
  Description,
  ArrowForward
} from '@mui/icons-material';

const HomePage: React.FC = () => {
  const navigate = useNavigate();

  const features = [
    {
      icon: <Face />,
      title: 'Face Authentication',
      description: 'Secure face verification with liveness detection',
      step: 'Step 0'
    },
    {
      icon: <Upload />,
      title: 'Image Protection',
      description: 'Upload and secure your private images with encryption',
      step: 'Steps 1-4'
    },
    {
      icon: <Search />,
      title: 'Web Scanning',
      description: 'AI-powered scanning across multiple platforms',
      step: 'Steps 5-8'
    },
    {
      icon: <Report />,
      title: 'Removal Reports',
      description: 'Generate legal removal requests with evidence',
      step: 'Step 9'
    },
    {
      icon: <MonitorHeart />,
      title: 'Continuous Monitoring',
      description: '24/7 monitoring for new unauthorized sharing',
      step: 'Step 10'
    }
  ];

  const platforms = [
    'Reddit',
    'YouTube',
    'Public Forums',
    'Image Boards',
    'Social Media'
  ];

  const riskLevels = [
    { level: 'Critical', color: 'error', description: '≥75% confidence, immediate action required' },
    { level: 'High', color: 'warning', description: '50-75% confidence, likely matches' },
    { level: 'Normal', color: 'info', description: '25-50% confidence, potential matches' },
    { level: 'Info', color: 'success', description: '<25% confidence, low-risk matches' }
  ];

  return (
    <Box>
      {/* Hero Section */}
      <Box sx={{ textAlign: 'center', mb: 6 }}>
        <Typography variant="h2" component="h1" gutterBottom sx={{ fontWeight: 'bold' }}>
          🔍 Image Leak Detector
        </Typography>
        <Typography variant="h5" color="textSecondary" sx={{ mb: 4 }}>
          AI-Powered Privacy Protection System
        </Typography>
        <Typography variant="body1" sx={{ mb: 4, maxWidth: 800, mx: 'auto' }}>
          Protect your private images and videos from unauthorized sharing across the web. 
          Our 10-step AI pipeline combines face recognition, semantic analysis, and multi-signal 
          verification to detect leaks with industry-leading accuracy.
        </Typography>
        
        <Box sx={{ display: 'flex', gap: 2, justifyContent: 'center', flexWrap: 'wrap' }}>
          <Button 
            variant="contained" 
            size="large" 
            onClick={() => navigate('/verify')}
            startIcon={<Security />}
            sx={{ fontSize: '1.1rem', px: 4, py: 1.5 }}
          >
            Start Face Verification
          </Button>
          <Button 
            variant="outlined" 
            size="large" 
            onClick={() => navigate('/dashboard')}
            startIcon={<Visibility />}
            sx={{ fontSize: '1.1rem', px: 4, py: 1.5 }}
          >
            View Dashboard
          </Button>
        </Box>
      </Box>

      {/* Features Grid */}
      <Typography variant="h4" component="h2" gutterBottom align="center" sx={{ mb: 4 }}>
        Complete Detection Pipeline
      </Typography>
      
      <Grid container spacing={3} sx={{ mb: 6 }}>
        {features.map((feature, index) => (
          <Grid item xs={12} md={6} lg={4} key={index}>
            <Card 
              sx={{ 
                height: '100%', 
                cursor: 'pointer',
                transition: 'transform 0.2s, box-shadow 0.2s',
                '&:hover': {
                  transform: 'translateY(-4px)',
                  boxShadow: 4
                }
              }}
              onClick={() => {
                if (index === 0) navigate('/verify');
                else if (index === 1) navigate('/upload');
                else navigate('/dashboard');
              }}
            >
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <Box sx={{ mr: 2, color: 'primary.main' }}>
                    {feature.icon}
                  </Box>
                  <Chip label={feature.step} color="primary" size="small" />
                </Box>
                <Typography variant="h6" component="h3" gutterBottom>
                  {feature.title}
                </Typography>
                <Typography variant="body2" color="textSecondary">
                  {feature.description}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Technical Details */}
      <Grid container spacing={4} sx={{ mb: 6 }}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h5" component="h3" gutterBottom>
                🎯 Risk Assessment
              </Typography>
              <Typography variant="body2" color="textSecondary" sx={{ mb: 2 }}>
                Multi-signal verification with sophisticated risk scoring:
              </Typography>
              <List dense>
                {riskLevels.map((risk, index) => (
                  <ListItem key={index} sx={{ py: 0.5 }}>
                    <ListItemIcon sx={{ minWidth: 36 }}>
                      <Chip 
                        label={risk.level} 
                        color={risk.color as any}
                        size="small" 
                        variant="outlined"
                      />
                    </ListItemIcon>
                    <ListItemText 
                      primary={risk.description}
                      primaryTypographyProps={{ variant: 'body2' }}
                    />
                  </ListItem>
                ))}
              </List>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h5" component="h3" gutterBottom>
                🌐 Platform Coverage
              </Typography>
              <Typography variant="body2" color="textSecondary" sx={{ mb: 2 }}>
                Monitors images across multiple platforms:
              </Typography>
              <List dense>
                {platforms.map((platform, index) => (
                  <ListItem key={index} sx={{ py: 0.5 }}>
                    <ListItemIcon sx={{ minWidth: 36 }}>
                      <ArrowForward color="primary" fontSize="small" />
                    </ListItemIcon>
                    <ListItemText 
                      primary={platform}
                      primaryTypographyProps={{ variant: 'body2' }}
                    />
                  </ListItem>
                ))}
              </List>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Technical Overview */}
      <Card sx={{ mb: 4 }}>
        <CardContent>
          <Typography variant="h5" component="h3" gutterBottom>
            🤖 AI Technology Stack
          </Typography>
          <Grid container spacing={2}>
            <Grid item xs={12} md={4}>
              <Typography variant="h6" gutterBottom>Face Recognition</Typography>
              <Typography variant="body2" color="textSecondary">
                • MTCNN, dlib, MediaPipe<br/>
                • InsightFace embeddings<br/>
                • Liveness detection<br/>
                • 128/512-dim feature vectors
              </Typography>
            </Grid>
            <Grid item xs={12} md={4}>
              <Typography variant="h6" gutterBottom>Semantic Analysis</Typography>
              <Typography variant="body2" color="textSecondary">
                • CLIP vision transformer<br/>
                • Perceptual hashing<br/>
                • OCR text extraction<br/>
                • EXIF metadata analysis
              </Typography>
            </Grid>
            <Grid item xs={12} md={4}>
              <Typography variant="h6" gutterBottom>Vector Search</Typography>
              <Typography variant="body2" color="textSecondary">
                • FAISS similarity search<br/>
                • Cosine distance metrics<br/>
                • Multi-signal verification<br/>
                • Real-time indexing
              </Typography>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      {/* Call to Action */}
      <Box sx={{ textAlign: 'center', py: 4 }}>
        <Typography variant="h5" component="h3" gutterBottom>
          Ready to Protect Your Privacy?
        </Typography>
        <Typography variant="body1" color="textSecondary" sx={{ mb: 3 }}>
          Start with face verification and upload your first protected image.
        </Typography>
        <Button 
          variant="contained" 
          size="large" 
          onClick={() => navigate('/verify')}
          startIcon={<Security />}
          sx={{ fontSize: '1.2rem', px: 6, py: 2 }}
        >
          Begin Verification
        </Button>
      </Box>
    </Box>
  );
};

export default HomePage;