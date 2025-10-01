"""
Step 2: Face Detection and Alignment Service
Uses MTCNN, dlib, OpenCV, and MediaPipe for robust face detection and alignment
"""

import cv2
import numpy as np
import logging
from typing import List, Tuple, Optional, Dict, Any
from dataclasses import dataclass
from pathlib import Path
import json

import dlib
import face_recognition
from mtcnn import MTCNN
import mediapipe as mp
from PIL import Image

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class FaceDetection:
    """Face detection result"""
    bbox: Tuple[int, int, int, int]  # (x, y, width, height)
    confidence: float
    landmarks: Optional[np.ndarray] = None
    aligned_face: Optional[np.ndarray] = None
    detection_method: str = "unknown"


@dataclass
class ProcessedImage:
    """Processed image with detected faces"""
    image_path: str
    original_shape: Tuple[int, int]
    faces: List[FaceDetection]
    full_image_crop: np.ndarray
    processing_metadata: Dict[str, Any]


class FaceDetectionService:
    """Service for detecting and aligning faces using multiple methods"""
    
    def __init__(self):
        self.mtcnn_detector = None
        self.dlib_detector = None
        self.dlib_predictor = None
        self.mp_face_detection = None
        self.mp_face_mesh = None
        self._initialize_detectors()
    
    def _initialize_detectors(self):
        """Initialize all face detection models"""
        try:
            # Initialize MTCNN
            self.mtcnn_detector = MTCNN(min_face_size=20)
            logger.info("MTCNN detector initialized")
            
            # Initialize dlib
            self.dlib_detector = dlib.get_frontal_face_detector()
            # Note: In production, download shape_predictor_68_face_landmarks.dat
            # predictor_path = "models/shape_predictor_68_face_landmarks.dat"
            # if Path(predictor_path).exists():
            #     self.dlib_predictor = dlib.shape_predictor(predictor_path)
            logger.info("Dlib detector initialized")
            
            # Initialize MediaPipe
            mp_face_detection = mp.solutions.face_detection
            mp_face_mesh = mp.solutions.face_mesh
            self.mp_face_detection = mp_face_detection.FaceDetection(
                model_selection=1, min_detection_confidence=0.5
            )
            self.mp_face_mesh = mp_face_mesh.FaceMesh(
                static_image_mode=True,
                max_num_faces=10,
                refine_landmarks=True,
                min_detection_confidence=0.5
            )
            logger.info("MediaPipe detectors initialized")
            
        except Exception as e:
            logger.error(f"Error initializing detectors: {str(e)}")
    
    async def detect_and_align_faces(
        self, 
        image: np.ndarray, 
        image_path: str = "",
        methods: List[str] = ["mtcnn", "face_recognition", "mediapipe"]
    ) -> ProcessedImage:
        """Detect and align faces using specified methods"""
        
        if image is None or image.size == 0:
            raise ValueError("Invalid input image")
        
        original_shape = image.shape[:2]
        all_faces = []
        processing_metadata = {
            "methods_used": methods,
            "original_dimensions": original_shape,
            "total_faces_detected": 0
        }
        
        # Try each detection method
        for method in methods:
            try:
                faces = await self._detect_faces_single_method(image, method)
                all_faces.extend(faces)
                processing_metadata[f"{method}_faces"] = len(faces)
                logger.info(f"{method} detected {len(faces)} faces")
                
            except Exception as e:
                logger.error(f"Error with {method} detection: {str(e)}")
                processing_metadata[f"{method}_error"] = str(e)
        
        # Remove duplicate detections
        unique_faces = self._remove_duplicate_detections(all_faces)
        processing_metadata["total_faces_detected"] = len(unique_faces)
        
        # Align faces
        aligned_faces = []
        for face in unique_faces:
            try:
                aligned_face = self._align_face(image, face)
                if aligned_face is not None:
                    face.aligned_face = aligned_face
                aligned_faces.append(face)
                
            except Exception as e:
                logger.error(f"Error aligning face: {str(e)}")
                aligned_faces.append(face)  # Keep unaligned face
        
        # Create full image crop (for non-face matching)
        full_image_crop = self._create_full_image_crop(image)
        
        return ProcessedImage(
            image_path=image_path,
            original_shape=original_shape,
            faces=aligned_faces,
            full_image_crop=full_image_crop,
            processing_metadata=processing_metadata
        )
    
    async def _detect_faces_single_method(
        self, 
        image: np.ndarray, 
        method: str
    ) -> List[FaceDetection]:
        """Detect faces using a single method"""
        
        if method == "mtcnn":
            return self._detect_mtcnn(image)
        elif method == "dlib":
            return self._detect_dlib(image)
        elif method == "face_recognition":
            return self._detect_face_recognition(image)
        elif method == "mediapipe":
            return self._detect_mediapipe(image)
        elif method == "opencv":
            return self._detect_opencv(image)
        else:
            logger.warning(f"Unknown detection method: {method}")
            return []
    
    def _detect_mtcnn(self, image: np.ndarray) -> List[FaceDetection]:
        """Detect faces using MTCNN"""
        faces = []
        
        if self.mtcnn_detector is None:
            return faces
        
        try:
            # Convert BGR to RGB for MTCNN
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Detect faces
            results = self.mtcnn_detector.detect_faces(rgb_image)
            
            for result in results:
                bbox = result['box']
                confidence = result['confidence']
                keypoints = result['keypoints']
                
                # Convert keypoints to landmarks array
                landmarks = np.array([
                    [keypoints['left_eye'][0], keypoints['left_eye'][1]],
                    [keypoints['right_eye'][0], keypoints['right_eye'][1]],
                    [keypoints['nose'][0], keypoints['nose'][1]],
                    [keypoints['mouth_left'][0], keypoints['mouth_left'][1]],
                    [keypoints['mouth_right'][0], keypoints['mouth_right'][1]]
                ])
                
                faces.append(FaceDetection(
                    bbox=tuple(bbox),
                    confidence=confidence,
                    landmarks=landmarks,
                    detection_method="mtcnn"
                ))
                
        except Exception as e:
            logger.error(f"MTCNN detection error: {str(e)}")
        
        return faces
    
    def _detect_dlib(self, image: np.ndarray) -> List[FaceDetection]:
        """Detect faces using dlib"""
        faces = []
        
        if self.dlib_detector is None:
            return faces
        
        try:
            # Convert to grayscale for dlib
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            detected_faces = self.dlib_detector(gray)
            
            for face in detected_faces:
                bbox = (face.left(), face.top(), 
                       face.width(), face.height())
                
                # Get landmarks if predictor is available
                landmarks = None
                if self.dlib_predictor is not None:
                    shape = self.dlib_predictor(gray, face)
                    landmarks = np.array([[p.x, p.y] for p in shape.parts()])
                
                faces.append(FaceDetection(
                    bbox=bbox,
                    confidence=1.0,  # dlib doesn't provide confidence
                    landmarks=landmarks,
                    detection_method="dlib"
                ))
                
        except Exception as e:
            logger.error(f"Dlib detection error: {str(e)}")
        
        return faces
    
    def _detect_face_recognition(self, image: np.ndarray) -> List[FaceDetection]:
        """Detect faces using face_recognition library"""
        faces = []
        
        try:
            # Convert BGR to RGB
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Detect face locations and landmarks
            face_locations = face_recognition.face_locations(rgb_image, model="hog")
            face_landmarks_list = face_recognition.face_landmarks(rgb_image, face_locations)
            
            for i, (top, right, bottom, left) in enumerate(face_locations):
                bbox = (left, top, right - left, bottom - top)
                
                # Get landmarks if available
                landmarks = None
                if i < len(face_landmarks_list):
                    face_landmarks = face_landmarks_list[i]
                    # Convert to simple array format (key points only)
                    landmarks = np.array([
                        face_landmarks['left_eye'][0] if 'left_eye' in face_landmarks else [0, 0],
                        face_landmarks['right_eye'][0] if 'right_eye' in face_landmarks else [0, 0],
                        face_landmarks['nose_tip'][0] if 'nose_tip' in face_landmarks else [0, 0],
                        face_landmarks['top_lip'][0] if 'top_lip' in face_landmarks else [0, 0],
                        face_landmarks['bottom_lip'][0] if 'bottom_lip' in face_landmarks else [0, 0]
                    ])
                
                faces.append(FaceDetection(
                    bbox=bbox,
                    confidence=1.0,  # face_recognition doesn't provide confidence
                    landmarks=landmarks,
                    detection_method="face_recognition"
                ))
                
        except Exception as e:
            logger.error(f"Face_recognition detection error: {str(e)}")
        
        return faces
    
    def _detect_mediapipe(self, image: np.ndarray) -> List[FaceDetection]:
        """Detect faces using MediaPipe"""
        faces = []
        
        if self.mp_face_detection is None:
            return faces
        
        try:
            # Convert BGR to RGB
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            height, width = image.shape[:2]
            
            # Detect faces
            results = self.mp_face_detection.process(rgb_image)
            
            if results.detections:
                for detection in results.detections:
                    # Get bounding box
                    bbox_c = detection.location_data.relative_bounding_box
                    bbox = (
                        int(bbox_c.xmin * width),
                        int(bbox_c.ymin * height),
                        int(bbox_c.width * width),
                        int(bbox_c.height * height)
                    )
                    
                    confidence = detection.score[0]
                    
                    # Get key points
                    landmarks = None
                    if detection.location_data.relative_keypoints:
                        landmarks = np.array([
                            [int(kp.x * width), int(kp.y * height)]
                            for kp in detection.location_data.relative_keypoints
                        ])
                    
                    faces.append(FaceDetection(
                        bbox=bbox,
                        confidence=confidence,
                        landmarks=landmarks,
                        detection_method="mediapipe"
                    ))
                    
        except Exception as e:
            logger.error(f"MediaPipe detection error: {str(e)}")
        
        return faces
    
    def _detect_opencv(self, image: np.ndarray) -> List[FaceDetection]:
        """Detect faces using OpenCV Haar cascades"""
        faces = []
        
        try:
            # Load Haar cascade (you might need to download this)
            face_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            )
            
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            detected_faces = face_cascade.detectMultiScale(
                gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30)
            )
            
            for (x, y, w, h) in detected_faces:
                faces.append(FaceDetection(
                    bbox=(x, y, w, h),
                    confidence=1.0,  # OpenCV doesn't provide confidence
                    landmarks=None,
                    detection_method="opencv"
                ))
                
        except Exception as e:
            logger.error(f"OpenCV detection error: {str(e)}")
        
        return faces
    
    def _remove_duplicate_detections(
        self, 
        faces: List[FaceDetection], 
        iou_threshold: float = 0.5
    ) -> List[FaceDetection]:
        """Remove duplicate face detections using IoU"""
        if len(faces) <= 1:
            return faces
        
        # Sort by confidence (highest first)
        faces.sort(key=lambda x: x.confidence, reverse=True)
        
        unique_faces = []
        
        for face in faces:
            is_duplicate = False
            
            for unique_face in unique_faces:
                iou = self._calculate_iou(face.bbox, unique_face.bbox)
                if iou > iou_threshold:
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                unique_faces.append(face)
        
        return unique_faces
    
    def _calculate_iou(self, bbox1: Tuple[int, int, int, int], bbox2: Tuple[int, int, int, int]) -> float:
        """Calculate Intersection over Union (IoU) of two bounding boxes"""
        x1, y1, w1, h1 = bbox1
        x2, y2, w2, h2 = bbox2
        
        # Calculate intersection
        xi1 = max(x1, x2)
        yi1 = max(y1, y2)
        xi2 = min(x1 + w1, x2 + w2)
        yi2 = min(y1 + h1, y2 + h2)
        
        if xi2 <= xi1 or yi2 <= yi1:
            return 0.0
        
        intersection = (xi2 - xi1) * (yi2 - yi1)
        
        # Calculate union
        area1 = w1 * h1
        area2 = w2 * h2
        union = area1 + area2 - intersection
        
        return intersection / union if union > 0 else 0.0
    
    def _align_face(self, image: np.ndarray, face: FaceDetection) -> Optional[np.ndarray]:
        """Align face using landmarks"""
        if face.landmarks is None or len(face.landmarks) < 2:
            # If no landmarks, just crop the face region
            x, y, w, h = face.bbox
            return image[y:y+h, x:x+w]
        
        try:
            # Use the first two landmarks as eye points for alignment
            left_eye = face.landmarks[0]
            right_eye = face.landmarks[1] if len(face.landmarks) > 1 else face.landmarks[0]
            
            # Calculate angle between eyes
            dy = right_eye[1] - left_eye[1]
            dx = right_eye[0] - left_eye[0]
            angle = np.degrees(np.arctan2(dy, dx))
            
            # Calculate center point
            center = ((left_eye[0] + right_eye[0]) // 2, (left_eye[1] + right_eye[1]) // 2)
            
            # Create rotation matrix
            M = cv2.getRotationMatrix2D(center, angle, 1.0)
            
            # Rotate image
            aligned = cv2.warpAffine(image, M, (image.shape[1], image.shape[0]))
            
            # Crop face region from aligned image
            x, y, w, h = face.bbox
            aligned_face = aligned[y:y+h, x:x+w]
            
            # Resize to standard size
            if aligned_face.shape[0] > 0 and aligned_face.shape[1] > 0:
                aligned_face = cv2.resize(aligned_face, (160, 160))
                return aligned_face
            
        except Exception as e:
            logger.error(f"Error aligning face: {str(e)}")
        
        # Fallback: just crop without alignment
        x, y, w, h = face.bbox
        face_crop = image[y:y+h, x:x+w]
        if face_crop.shape[0] > 0 and face_crop.shape[1] > 0:
            return cv2.resize(face_crop, (160, 160))
        
        return None
    
    def _create_full_image_crop(self, image: np.ndarray) -> np.ndarray:
        """Create a standardized crop of the full image for non-face matching"""
        # Resize image to standard size while maintaining aspect ratio
        height, width = image.shape[:2]
        target_size = 224
        
        if width > height:
            new_width = target_size
            new_height = int(height * target_size / width)
        else:
            new_height = target_size
            new_width = int(width * target_size / height)
        
        resized = cv2.resize(image, (new_width, new_height))
        
        # Pad to square if needed
        if new_width != new_height:
            delta_w = target_size - new_width
            delta_h = target_size - new_height
            top, bottom = delta_h // 2, delta_h - (delta_h // 2)
            left, right = delta_w // 2, delta_w - (delta_w // 2)
            
            resized = cv2.copyMakeBorder(
                resized, top, bottom, left, right, cv2.BORDER_CONSTANT, value=[0, 0, 0]
            )
        
        return resized


# Singleton instance
face_detection_service = FaceDetectionService()