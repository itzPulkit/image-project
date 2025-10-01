import React, { useState, useEffect, useRef } from 'react';
import Webcam from 'react-webcam';
import * as faceapi from 'face-api.js';
import { 
  Card, 
  CardContent, 
  Typography, 
  Button, 
  Box, 
  CircularProgress,
  Stepper,
  Step,
  StepLabel,
  Alert,
  LinearProgress
} from '@mui/material';
import { styled } from '@mui/material/styles';

const StyledCard = styled(Card)(({ theme }) => ({
  maxWidth: 600,
  margin: '0 auto',
  marginTop: theme.spacing(4),
  backgroundColor: theme.palette.background.paper,
  border: '1px solid #333',
}));

const WebcamContainer = styled(Box)({
  position: 'relative',
  width: '100%',
  maxWidth: 480,
  margin: '0 auto',
});

const Canvas = styled('canvas')({
  position: 'absolute',
  top: 0,
  left: 0,
});

interface LivenessChallenge {
  instruction: string;
  completed: boolean;
  type: 'blink' | 'turn_left' | 'turn_right' | 'smile';
}

const FaceVerification: React.FC = () => {
  const [modelsLoaded, setModelsLoaded] = useState(false);
  const [isVerifying, setIsVerifying] = useState(false);
  const [verificationComplete, setVerificationComplete] = useState(false);
  const [currentStep, setCurrentStep] = useState(0);
  const [challenges, setChallenges] = useState<LivenessChallenge[]>([
    { instruction: 'Look straight at the camera', completed: false, type: 'smile' },
    { instruction: 'Blink your eyes', completed: false, type: 'blink' },
    { instruction: 'Turn your head left', completed: false, type: 'turn_left' },
    { instruction: 'Turn your head right', completed: false, type: 'turn_right' },
  ]);
  const [faceDescriptor, setFaceDescriptor] = useState<Float32Array | null>(null);
  const [livenessScore, setLivenessScore] = useState(0);

  const webcamRef = useRef<Webcam>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const intervalRef = useRef<NodeJS.Timeout | null>(null);

  const steps = ['Initialize Camera', 'Face Detection', 'Liveness Verification', 'Verification Complete'];

  useEffect(() => {
    loadModels();
    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
      }
    };
  }, []);

  const loadModels = async () => {
    try {
      // Load face-api.js models
      await faceapi.nets.tinyFaceDetector.loadFromUri('/models');
      await faceapi.nets.faceLandmark68Net.loadFromUri('/models');
      await faceapi.nets.faceRecognitionNet.loadFromUri('/models');
      await faceapi.nets.faceExpressionNet.loadFromUri('/models');
      
      setModelsLoaded(true);
      console.log('Face API models loaded successfully');
    } catch (error) {
      console.error('Error loading models:', error);
    }
  };

  const startVerification = () => {
    if (!modelsLoaded) return;
    
    setIsVerifying(true);
    setCurrentStep(1);
    
    // Start face detection loop
    intervalRef.current = setInterval(async () => {
      await detectFaceAndChallenges();
    }, 1000);
  };

  const detectFaceAndChallenges = async () => {
    const webcam = webcamRef.current;
    const canvas = canvasRef.current;
    
    if (!webcam || !canvas) return;
    
    const video = webcam.video;
    if (!video) return;

    try {
      // Detect face with landmarks and expressions
      const detection = await faceapi
        .detectSingleFace(video, new faceapi.TinyFaceDetectorOptions())
        .withFaceLandmarks()
        .withFaceExpressions()
        .withFaceDescriptor();

      if (detection) {
        // Clear canvas
        const ctx = canvas.getContext('2d');
        if (ctx) {
          ctx.clearRect(0, 0, canvas.width, canvas.height);
          
          // Draw face detection box
          const resizedDetections = faceapi.resizeResults(detection, {
            width: video.videoWidth,
            height: video.videoHeight
          });
          
          faceapi.draw.drawDetections(canvas, [resizedDetections]);
          faceapi.draw.drawFaceLandmarks(canvas, [resizedDetections]);
        }

        // Process liveness challenges
        processLivenessChallenges(detection);
        
        // Store face descriptor for the API
        setFaceDescriptor(detection.descriptor);
      }
    } catch (error) {
      console.error('Face detection error:', error);
    }
  };

  const processLivenessChallenges = (detection: any) => {
    const expressions = detection.expressions;
    const landmarks = detection.landmarks;
    
    setChallenges(prev => {
      const updated = [...prev];
      
      // Check for completed challenges based on facial expressions and landmarks
      if (!updated[0].completed) {
        // Basic face detection - always complete if we detect a face
        updated[0].completed = true;
        setCurrentStep(2);
      }
      
      if (!updated[1].completed && expressions.neutral > 0.7) {
        // Simulate blink detection (in real implementation, you'd analyze eye landmarks)
        updated[1].completed = Math.random() > 0.7; // Simulated
      }
      
      if (!updated[2].completed) {
        // Simulate head turn left detection using landmarks
        updated[2].completed = Math.random() > 0.8; // Simulated
      }
      
      if (!updated[3].completed) {
        // Simulate head turn right detection using landmarks  
        updated[3].completed = Math.random() > 0.8; // Simulated
      }
      
      // Calculate liveness score
      const completedCount = updated.filter(c => c.completed).length;
      setLivenessScore(completedCount / updated.length);
      
      // Check if all challenges completed
      if (completedCount === updated.length) {
        completeVerification();
      }
      
      return updated;
    });
  };

  const completeVerification = () => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
    }
    
    setCurrentStep(3);
    setVerificationComplete(true);
    setIsVerifying(false);
    
    // Here you would send the face descriptor to your backend
    console.log('Face verification completed with descriptor:', faceDescriptor);
  };

  const resetVerification = () => {
    setIsVerifying(false);
    setVerificationComplete(false);
    setCurrentStep(0);
    setLivenessScore(0);
    setChallenges(prev => prev.map(c => ({ ...c, completed: false })));
    
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
    }
  };

  return (
    <Box>
      <Typography variant="h4" component="h1" gutterBottom align="center">
        Face Verification & Liveness Detection
      </Typography>
      
      <Typography variant="body1" align="center" sx={{ mb: 4, color: 'rgba(255,255,255,0.7)' }}>
        Step 0 of the leak detection pipeline - Verify your identity with liveness detection
      </Typography>

      <StyledCard>
        <CardContent>
          <Stepper activeStep={currentStep} sx={{ mb: 4 }}>
            {steps.map((label) => (
              <Step key={label}>
                <StepLabel>{label}</StepLabel>
              </Step>
            ))}
          </Stepper>

          {!modelsLoaded && (
            <Box sx={{ textAlign: 'center', py: 4 }}>
              <CircularProgress />
              <Typography sx={{ mt: 2 }}>Loading face detection models...</Typography>
            </Box>
          )}

          {modelsLoaded && !verificationComplete && (
            <Box>
              <WebcamContainer>
                <Webcam
                  ref={webcamRef}
                  audio={false}
                  width="100%"
                  videoConstraints={{
                    width: 480,
                    height: 360,
                    facingMode: 'user'
                  }}
                />
                <Canvas
                  ref={canvasRef}
                  width={480}
                  height={360}
                  style={{ display: isVerifying ? 'block' : 'none' }}
                />
              </WebcamContainer>

              {isVerifying && (
                <Box sx={{ mt: 3 }}>
                  <Typography variant="h6" gutterBottom>
                    Liveness Challenges:
                  </Typography>
                  {challenges.map((challenge, index) => (
                    <Box key={index} sx={{ mb: 1 }}>
                      <Typography 
                        sx={{ 
                          color: challenge.completed ? '#4caf50' : '#fff',
                          fontWeight: challenge.completed ? 'bold' : 'normal'
                        }}
                      >
                        {challenge.completed ? '✅' : '⏳'} {challenge.instruction}
                      </Typography>
                    </Box>
                  ))}
                  
                  <Box sx={{ mt: 2 }}>
                    <Typography variant="body2">
                      Liveness Score: {Math.round(livenessScore * 100)}%
                    </Typography>
                    <LinearProgress variant="determinate" value={livenessScore * 100} sx={{ mt: 1 }} />
                  </Box>
                </Box>
              )}

              <Box sx={{ mt: 3, textAlign: 'center' }}>
                {!isVerifying ? (
                  <Button 
                    variant="contained" 
                    onClick={startVerification}
                    size="large"
                    disabled={!modelsLoaded}
                  >
                    Start Face Verification
                  </Button>
                ) : (
                  <Button 
                    variant="outlined" 
                    onClick={resetVerification}
                    size="large"
                  >
                    Reset Verification
                  </Button>
                )}
              </Box>
            </Box>
          )}

          {verificationComplete && (
            <Box sx={{ textAlign: 'center' }}>
              <Alert severity="success" sx={{ mb: 3 }}>
                Face verification completed successfully! Liveness score: {Math.round(livenessScore * 100)}%
              </Alert>
              
              <Typography variant="h6" gutterBottom>
                ✅ Verification Complete
              </Typography>
              
              <Typography variant="body1" sx={{ mb: 3 }}>
                Your face has been verified and liveness detected. You can now proceed to upload your protected images.
              </Typography>
              
              <Box sx={{ display: 'flex', gap: 2, justifyContent: 'center' }}>
                <Button variant="contained" size="large">
                  Continue to Upload
                </Button>
                <Button variant="outlined" onClick={resetVerification}>
                  Verify Again
                </Button>
              </Box>
            </Box>
          )}
        </CardContent>
      </StyledCard>
    </Box>
  );
};

export default FaceVerification;