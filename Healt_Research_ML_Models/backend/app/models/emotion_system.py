"""
emotion_system.py

Enhanced emotion detection system with EfficientNet-B0 backbone:
- Load and use the trained EfficientNet-B0 model for Indian emotion classification
- Detect emotions from images, video, or webcam with face detection
- Backend functions for API integration
- Support for 8 emotion classes: Anger, Confused, Excited, Fear, Happy, Sadness, Surprised, Thaughtful

Model: EfficientNet-B0 (lightweight, accurate, fast)
Classes: ['Anger', 'Confused', 'Excited', 'Fear', 'Happy', 'Sadness', 'Surprised', 'Thaughtful']
Image Size: 224x224

Usage:
    # Single image prediction
    from emotion_system import EmotionDetector
    detector = EmotionDetector(model_path='best_new_emotion_model.pt')
    result = detector.predict_image('path/to/image.jpg')
    
    # Webcam inference
    detector.run_webcam()
    
    # Batch prediction
    results = detector.predict_batch(['img1.jpg', 'img2.jpg'])
"""

import os
import time
import json
import base64
from io import BytesIO
from typing import List, Dict, Tuple, Optional, Union
from collections import deque, defaultdict
from datetime import datetime, timedelta
import numpy as np
from PIL import Image
import logging

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
import torchvision.transforms as T

try:
    import timm
    TIMM_AVAILABLE = True
except ImportError:
    TIMM_AVAILABLE = False
    print("Warning: timm not installed. Install with: pip install timm")

import cv2

try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    print("Warning: mediapipe not installed. Install with: pip install mediapipe")

# Optional Mongo
try:
    from pymongo import MongoClient
    MONGODB_AVAILABLE = True
except ImportError:
    MONGODB_AVAILABLE = False

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# -----------------------
# Config / constants
# -----------------------
EMOTION_CLASSES = ['Anger', 'Confused', 'Excited', 'Fear', 'Happy', 'Sadness', 'Surprised', 'Thaughtful']
NUM_CLASSES = len(EMOTION_CLASSES)
IMG_SIZE = 224

# -----------------------
# Model Architecture (matches training)
# -----------------------
class EfficientEmotionNet(nn.Module):
    """Optimized model using EfficientNet-B0 backbone
    
    Architecture:
    - EfficientNet-B0 pretrained backbone (5M parameters)
    - Custom classifier with dropout and batch normalization
    - 8 emotion classes output
    """
    
    def __init__(self, num_classes=8, dropout=0.4):
        super(EfficientEmotionNet, self).__init__()
        
        if not TIMM_AVAILABLE:
            raise ImportError("timm library required. Install with: pip install timm")
        
        # EfficientNet-B0 backbone (pretrained)
        self.backbone = timm.create_model('efficientnet_b0', pretrained=True, num_classes=0)
        feature_size = self.backbone.num_features  # 1280 for EfficientNet-B0
        
        # Custom classifier
        self.classifier = nn.Sequential(
            nn.Dropout(dropout),
            nn.Linear(feature_size, 512),
            nn.BatchNorm1d(512),
            nn.ReLU(),
            nn.Dropout(dropout * 0.5),
            nn.Linear(512, 256),
            nn.BatchNorm1d(256),
            nn.ReLU(),
            nn.Dropout(dropout * 0.5),
            nn.Linear(256, num_classes)
        )
    
    def forward(self, x):
        # Extract features
        features = self.backbone(x)
        # Classify
        output = self.classifier(features)
        return output


# -----------------------
# Emotion Detection Class
# -----------------------
class EmotionDetector:
    """Main class for emotion detection with EfficientNet-B0"""
    
    def __init__(self, model_path: str, device: str = 'auto'):
        """
        Initialize the emotion detector
        
        Args:
            model_path: Path to the trained model (.pt file)
            device: 'auto', 'cuda', or 'cpu'
        """
        self.model_path = model_path
        
        # Set device
        if device == 'auto':
            self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        else:
            self.device = torch.device(device)
        
        logger.info(f"Using device: {self.device}")
        
        # Load model
        self.model = self._load_model()
        self.model.eval()
        
        # Initialize transforms
        self.transform = T.Compose([
            T.Resize((IMG_SIZE, IMG_SIZE)),
            T.ToTensor(),
            T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
        
        # Initialize face detector (MediaPipe or OpenCV)
        self.face_detector = None
        if MEDIAPIPE_AVAILABLE:
            self.mp_face = mp.solutions.face_detection.FaceDetection(
                model_selection=0, 
                min_detection_confidence=0.5
            )
            logger.info("Using MediaPipe for face detection")
        else:
            # Fallback to OpenCV Haar Cascade
            cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            self.face_cascade = cv2.CascadeClassifier(cascade_path)
            logger.info("Using OpenCV Haar Cascade for face detection")
    
    def _load_model(self) -> nn.Module:
        """Load the trained model from checkpoint"""
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(f"Model not found: {self.model_path}")
        
        logger.info(f"Loading model from: {self.model_path}")
        
        # Load checkpoint
        checkpoint = torch.load(self.model_path, map_location=self.device, weights_only=False)
        
        # Create model
        model = EfficientEmotionNet(num_classes=NUM_CLASSES, dropout=0.4)
        
        # Load state dict
        if isinstance(checkpoint, dict):
            if 'model_state' in checkpoint:
                model.load_state_dict(checkpoint['model_state'])
                logger.info(f"Model loaded - Val Acc: {checkpoint.get('val_acc', 0):.4f}")
            else:
                model.load_state_dict(checkpoint)
        else:
            model.load_state_dict(checkpoint)
        
        model.to(self.device)
        logger.info("Model loaded successfully")
        
        return model
    
    def detect_face(self, frame: np.ndarray, padding: float = 0.2) -> Optional[np.ndarray]:
        """
        Detect and crop face from frame
        
        Args:
            frame: BGR image from OpenCV
            padding: Padding around face (0.0 to 0.5)
        
        Returns:
            Cropped face image or None if no face detected
        """
        h, w = frame.shape[:2]
        
        if MEDIAPIPE_AVAILABLE:
            # MediaPipe detection
            img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.mp_face.process(img_rgb)
            
            if not results.detections:
                return None
            
            # Get first detection
            d = results.detections[0]
            bbox = d.location_data.relative_bounding_box
            x = int(bbox.xmin * w)
            y = int(bbox.ymin * h)
            bw = int(bbox.width * w)
            bh = int(bbox.height * h)
        else:
            # OpenCV Haar Cascade detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.1, 6, minSize=(80, 80))
            
            if len(faces) == 0:
                return None
            
            # Get largest face
            (x, y, bw, bh) = sorted(faces, key=lambda r: r[2]*r[3], reverse=True)[0]
        
        # Add padding
        px = int(bw * padding)
        py = int(bh * padding)
        x1 = max(0, x - px)
        y1 = max(0, y - py)
        x2 = min(w, x + bw + px)
        y2 = min(h, y + bh + py)
        
        crop = frame[y1:y2, x1:x2]
        
        if crop.size == 0:
            return None
        
        return crop
    
    def preprocess_image(self, image: Union[np.ndarray, Image.Image, str]) -> torch.Tensor:
        """
        Preprocess image for model input
        
        Args:
            image: numpy array (BGR), PIL Image, or path to image file
        
        Returns:
            Preprocessed tensor ready for model
        """
        # Convert to PIL Image
        if isinstance(image, str):
            img = Image.open(image).convert('RGB')
        elif isinstance(image, np.ndarray):
            img = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
        else:
            img = image.convert('RGB')
        
        # Apply transforms
        tensor = self.transform(img).unsqueeze(0)  # Add batch dimension
        return tensor.to(self.device)
    
    def predict(self, image: Union[np.ndarray, Image.Image, str], 
                detect_face: bool = True) -> Dict:
        """
        Predict emotion from image
        
        Args:
            image: Input image (numpy array, PIL Image, or path)
            detect_face: Whether to detect and crop face first
        
        Returns:
            Dictionary with prediction results:
            {
                'emotion': str,
                'confidence': float,
                'probabilities': dict,
                'all_scores': list,
                'face_detected': bool
            }
        """
        face_detected = False
        
        # Load image if path
        if isinstance(image, str):
            frame = cv2.imread(image)
            if frame is None:
                raise ValueError(f"Could not load image: {image}")
        elif isinstance(image, np.ndarray):
            frame = image
        else:
            frame = np.array(image)
            frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        
        # Detect face if requested
        if detect_face:
            face_crop = self.detect_face(frame)
            if face_crop is not None:
                frame = face_crop
                face_detected = True
        
        # Preprocess
        tensor = self.preprocess_image(frame)
        
        # Predict
        with torch.no_grad():
            output = self.model(tensor)
            probabilities = F.softmax(output, dim=1)[0]
            confidence, predicted_idx = torch.max(probabilities, 0)
        
        # Get results
        emotion = EMOTION_CLASSES[predicted_idx.item()]
        confidence_val = confidence.item()
        probs_dict = {EMOTION_CLASSES[i]: probabilities[i].item() 
                      for i in range(NUM_CLASSES)}
        
        result = {
            'emotion': emotion,
            'confidence': float(confidence_val),
            'probabilities': probs_dict,
            'all_scores': probabilities.cpu().numpy().tolist(),
            'face_detected': face_detected,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        return result
    
    def predict_batch(self, images: List[Union[str, np.ndarray, Image.Image]], 
                     detect_face: bool = True, batch_size: int = 32) -> List[Dict]:
        """
        Predict emotions for multiple images
        
        Args:
            images: List of images (paths, numpy arrays, or PIL Images)
            detect_face: Whether to detect faces
            batch_size: Batch size for processing
        
        Returns:
            List of prediction dictionaries
        """
        results = []
        
        for i in range(0, len(images), batch_size):
            batch = images[i:i+batch_size]
            for img in batch:
                try:
                    result = self.predict(img, detect_face=detect_face)
                    results.append(result)
                except Exception as e:
                    logger.error(f"Error processing image: {e}")
                    results.append({'error': str(e)})
        
        return results
    
    def predict_from_base64(self, base64_string: str, detect_face: bool = True) -> Dict:
        """
        Predict emotion from base64 encoded image
        
        Args:
            base64_string: Base64 encoded image string
            detect_face: Whether to detect face
        
        Returns:
            Prediction dictionary
        """
        # Decode base64
        img_data = base64.b64decode(base64_string)
        img = Image.open(BytesIO(img_data))
        
        return self.predict(img, detect_face=detect_face)
    
    def run_webcam(self, window_name: str = "Emotion Detection", 
                   show_probabilities: bool = True, save_results: bool = False):
        """
        Run real-time emotion detection on webcam
        
        Args:
            window_name: Name of the display window
            show_probabilities: Whether to show all emotion probabilities
            save_results: Whether to save detection results
        """
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            raise RuntimeError("Cannot open webcam")
        
        logger.info("Starting webcam emotion detection. Press 'q' to quit.")
        
        results_history = []
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Make prediction
                result = self.predict(frame, detect_face=True)
                
                if save_results:
                    results_history.append(result)
                
                # Display results
                emotion = result['emotion']
                confidence = result['confidence']
                
                # Draw text
                cv2.putText(frame, f"{emotion}: {confidence:.2f}", 
                           (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 
                           1.2, (0, 255, 0), 3)
                
                if show_probabilities:
                    y_offset = 80
                    for emo, prob in result['probabilities'].items():
                        text = f"{emo}: {prob:.2f}"
                        cv2.putText(frame, text, (10, y_offset), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 
                                   0.6, (255, 255, 255), 2)
                        y_offset += 30
                
                cv2.imshow(window_name, frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
        
        finally:
            cap.release()
            cv2.destroyAllWindows()
            
            if save_results and results_history:
                # Save results to JSON
                output_file = f"emotion_results_{int(time.time())}.json"
                with open(output_file, 'w') as f:
                    json.dump(results_history, f, indent=2)
                logger.info(f"Results saved to: {output_file}")


# -----------------------
# Video Processing Functions
# -----------------------
def process_video_file(detector: EmotionDetector, video_path: str, 
                      output_path: Optional[str] = None, 
                      save_json: bool = True) -> List[Dict]:
    """
    Process a video file and detect emotions frame by frame
    
    Args:
        detector: EmotionDetector instance
        video_path: Path to video file
        output_path: Path to save annotated video (optional)
        save_json: Whether to save results as JSON
    
    Returns:
        List of frame results
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"Cannot open video: {video_path}")
    
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    logger.info(f"Processing video: {video_path}")
    logger.info(f"FPS: {fps}, Resolution: {width}x{height}, Frames: {total_frames}")
    
    # Video writer
    writer = None
    if output_path:
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    results = []
    frame_count = 0
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Predict emotion
            result = detector.predict(frame, detect_face=True)
            result['frame_number'] = frame_count
            result['timestamp_video'] = frame_count / fps
            results.append(result)
            
            # Annotate frame
            if writer:
                emotion = result['emotion']
                confidence = result['confidence']
                cv2.putText(frame, f"{emotion}: {confidence:.2f}", 
                           (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 
                           1.0, (0, 255, 0), 2)
                writer.write(frame)
            
            frame_count += 1
            
            if frame_count % 30 == 0:
                logger.info(f"Processed {frame_count}/{total_frames} frames")
    
    finally:
        cap.release()
        if writer:
            writer.release()
            logger.info(f"Annotated video saved to: {output_path}")
        
        if save_json:
            json_path = video_path.replace('.mp4', '_emotions.json')
            with open(json_path, 'w') as f:
                json.dump(results, f, indent=2)
            logger.info(f"Results saved to: {json_path}")
    
    return results


# -----------------------
# Statistical Analysis Functions
# -----------------------
def analyze_emotion_distribution(results: List[Dict]) -> Dict:
    """
    Analyze emotion distribution from prediction results
    
    Args:
        results: List of prediction dictionaries
    
    Returns:
        Analysis dictionary with statistics
    """
    emotions_list = [r['emotion'] for r in results if 'emotion' in r]
    confidences = [r['confidence'] for r in results if 'confidence' in r]
    
    # Count emotions
    emotion_counts = defaultdict(int)
    for emo in emotions_list:
        emotion_counts[emo] += 1
    
    # Calculate statistics
    total = len(emotions_list)
    emotion_percentages = {emo: count/total*100 
                          for emo, count in emotion_counts.items()}
    
    # Confidence statistics
    avg_confidence = np.mean(confidences) if confidences else 0
    
    # Dominant emotion
    dominant_emotion = max(emotion_counts.items(), key=lambda x: x[1])[0] if emotion_counts else None
    
    analysis = {
        'total_predictions': total,
        'emotion_counts': dict(emotion_counts),
        'emotion_percentages': emotion_percentages,
        'average_confidence': float(avg_confidence),
        'dominant_emotion': dominant_emotion,
        'unique_emotions': len(emotion_counts),
        'timestamp': datetime.utcnow().isoformat()
    }
    
    return analysis


def calculate_emotional_score(results: List[Dict], 
                              weights: Optional[Dict[str, float]] = None) -> float:
    """
    Calculate overall emotional score based on predictions
    
    Args:
        results: List of prediction dictionaries
        weights: Optional weights for each emotion (default: negative emotions = 1, positive = -1)
    
    Returns:
        Emotional score (0-1, higher = more negative emotions)
    """
    if not weights:
        # Default weights (negative emotions positive, positive emotions negative)
        weights = {
            'Anger': 1.0,
            'Fear': 0.9,
            'Sadness': 0.8,
            'Confused': 0.6,
            'Surprised': 0.0,
            'Thaughtful': 0.0,
            'Happy': -0.8,
            'Excited': -0.9
        }
    
    if not results:
        return 0.0
    
    # Calculate weighted score
    total_score = 0.0
    total_weight = 0.0
    
    for result in results:
        if 'probabilities' in result:
            for emotion, prob in result['probabilities'].items():
                weight = weights.get(emotion, 0.0)
                total_score += prob * weight
                total_weight += abs(weight) * prob
    
    # Normalize to 0-1
    if total_weight > 0:
        normalized_score = (total_score / total_weight + 1) / 2  # Map from [-1,1] to [0,1]
    else:
        normalized_score = 0.5
    
    return float(np.clip(normalized_score, 0.0, 1.0))


# -----------------------
# MongoDB Integration (Optional)
# -----------------------
# -----------------------
# MongoDB Integration (Optional)
# -----------------------
class EmotionDatabase:
    """MongoDB database integration for storing emotion detection results"""
    
    def __init__(self, mongo_uri: str, db_name: str = "emotion_db", 
                 collection_name: str = "detections"):
        """
        Initialize MongoDB connection
        
        Args:
            mongo_uri: MongoDB connection URI
            db_name: Database name
            collection_name: Collection name
        """
        if not MONGODB_AVAILABLE:
            raise ImportError("pymongo not installed. Install with: pip install pymongo")
        
        self.client = MongoClient(mongo_uri)
        self.db = self.client[db_name]
        self.collection = self.db[collection_name]
        logger.info(f"Connected to MongoDB: {db_name}.{collection_name}")
    
    def insert_detection(self, result: Dict, session_id: Optional[str] = None) -> str:
        """
        Insert a single detection result
        
        Args:
            result: Prediction dictionary
            session_id: Optional session identifier
        
        Returns:
            Inserted document ID
        """
        doc = result.copy()
        doc['session_id'] = session_id or f"session_{int(time.time())}"
        doc['inserted_at'] = datetime.utcnow()
        
        inserted_id = self.collection.insert_one(doc).inserted_id
        return str(inserted_id)
    
    def insert_batch(self, results: List[Dict], session_id: Optional[str] = None) -> List[str]:
        """Insert multiple detection results"""
        session_id = session_id or f"session_{int(time.time())}"
        docs = []
        
        for result in results:
            doc = result.copy()
            doc['session_id'] = session_id
            doc['inserted_at'] = datetime.utcnow()
            docs.append(doc)
        
        inserted_ids = self.collection.insert_many(docs).inserted_ids
        return [str(id) for id in inserted_ids]
    
    def get_session_results(self, session_id: str) -> List[Dict]:
        """Get all results for a session"""
        results = list(self.collection.find({'session_id': session_id}))
        # Convert ObjectId to string
        for r in results:
            r['_id'] = str(r['_id'])
        return results
    
    def get_emotion_statistics(self, session_id: Optional[str] = None, 
                               start_time: Optional[datetime] = None,
                               end_time: Optional[datetime] = None) -> Dict:
        """
        Get emotion statistics
        
        Args:
            session_id: Optional session filter
            start_time: Optional start time filter
            end_time: Optional end time filter
        
        Returns:
            Statistics dictionary
        """
        query = {}
        if session_id:
            query['session_id'] = session_id
        if start_time or end_time:
            query['inserted_at'] = {}
            if start_time:
                query['inserted_at']['$gte'] = start_time
            if end_time:
                query['inserted_at']['$lte'] = end_time
        
        results = list(self.collection.find(query))
        
        if not results:
            return {'error': 'No results found'}
        
        # Analyze
        emotions = [r['emotion'] for r in results if 'emotion' in r]
        emotion_counts = defaultdict(int)
        for emo in emotions:
            emotion_counts[emo] += 1
        
        stats = {
            'total_detections': len(results),
            'emotion_counts': dict(emotion_counts),
            'emotion_percentages': {emo: count/len(results)*100 
                                   for emo, count in emotion_counts.items()},
            'query': query
        }
        
        return stats
    
    def close(self):
        """Close MongoDB connection"""
        self.client.close()
        logger.info("MongoDB connection closed")


# -----------------------
# Utility Functions
# -----------------------
def load_detector(model_path: str, device: str = 'auto') -> EmotionDetector:
    """
    Convenience function to load emotion detector
    
    Args:
        model_path: Path to model file
        device: 'auto', 'cuda', or 'cpu'
    
    Returns:
        EmotionDetector instance
    """
    return EmotionDetector(model_path=model_path, device=device)


def predict_single_image(model_path: str, image_path: str, 
                        detect_face: bool = True) -> Dict:
    """
    Quick single image prediction
    
    Args:
        model_path: Path to model
        image_path: Path to image
        detect_face: Whether to detect face
    
    Returns:
        Prediction dictionary
    """
    detector = load_detector(model_path)
    return detector.predict(image_path, detect_face=detect_face)


def get_model_info(model_path: str) -> Dict:
    """
    Get information about a trained model
    
    Args:
        model_path: Path to model checkpoint
    
    Returns:
        Model information dictionary
    """
    if not os.path.exists(model_path):
        return {'error': 'Model file not found'}
    
    checkpoint = torch.load(model_path, map_location='cpu', weights_only=False)
    
    info = {
        'model_path': model_path,
        'file_size_mb': os.path.getsize(model_path) / 1024 / 1024,
        'classes': EMOTION_CLASSES,
        'num_classes': NUM_CLASSES,
        'image_size': IMG_SIZE
    }
    
    if isinstance(checkpoint, dict):
        if 'val_acc' in checkpoint:
            info['validation_accuracy'] = checkpoint['val_acc']
        if 'val_f1' in checkpoint:
            info['validation_f1'] = checkpoint['val_f1']
        if 'epoch' in checkpoint:
            info['trained_epochs'] = checkpoint['epoch']
        if 'config' in checkpoint:
            info['config'] = checkpoint['config']
        if 'classes' in checkpoint:
            info['model_classes'] = checkpoint['classes']
    
    return info


# -----------------------
# CLI Interface (Legacy support)
# -----------------------
def main():
    """Main CLI interface"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Emotion Detection System')
    parser.add_argument('--mode', choices=['predict', 'webcam', 'video', 'info'], 
                       required=True, help='Operation mode')
    parser.add_argument('--model', type=str, default='best_new_emotion_model.pt',
                       help='Path to model file')
    parser.add_argument('--image', type=str, help='Path to image file')
    parser.add_argument('--video', type=str, help='Path to video file')
    parser.add_argument('--output', type=str, help='Output path for video')
    parser.add_argument('--no-face-detect', action='store_true',
                       help='Disable face detection')
    parser.add_argument('--device', type=str, default='auto',
                       choices=['auto', 'cuda', 'cpu'], help='Device to use')
    
    args = parser.parse_args()
    
    if args.mode == 'info':
        info = get_model_info(args.model)
        print(json.dumps(info, indent=2))
    
    elif args.mode == 'predict':
        if not args.image:
            print("Error: --image required for predict mode")
            return
        
        result = predict_single_image(args.model, args.image, 
                                     detect_face=not args.no_face_detect)
        print(json.dumps(result, indent=2))
    
    elif args.mode == 'webcam':
        detector = load_detector(args.model, args.device)
        detector.run_webcam()
    
    elif args.mode == 'video':
        if not args.video:
            print("Error: --video required for video mode")
            return
        
        detector = load_detector(args.model, args.device)
        results = process_video_file(detector, args.video, 
                                    output_path=args.output)
        print(f"Processed {len(results)} frames")


if __name__ == '__main__':
    main()
