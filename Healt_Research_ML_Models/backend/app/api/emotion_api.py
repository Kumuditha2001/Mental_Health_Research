

from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import base64
import io
import os
import sys
from datetime import datetime
import tempfile
import shutil
import uuid
from pathlib import Path
from bson import ObjectId
# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.emotion_system import (
    EmotionDetector, 
    get_model_info, 
    analyze_emotion_distribution,
    calculate_emotional_score,
    process_video_file,
    EmotionDatabase
)
from database.mongodb import client, init_collections

import numpy as np
from PIL import Image
import cv2

# -----------------------
# FastAPI App Setup
# -----------------------
app = FastAPI(
    title="Emotion Detection API",
    description="API for detecting emotions from images and videos using EfficientNet-B0",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------
# Global Variables
# -----------------------


BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "best_new_emotion_model.pt"

detector = None

# -----------------------
# Pydantic Models
# -----------------------
class EmotionPredictionResponse(BaseModel):
    emotion: str
    confidence: float
    probabilities: Dict[str, float]
    face_detected: bool
    timestamp: str

class SavePredictionsRequest(BaseModel):
    """Request to save emotion predictions to database"""
    session_id: str = Field(..., description="Session ID")
    doctor_id: str = Field(..., description="Doctor ID")
    patient_id: str = Field(..., description="Patient ID")
    predictions: List[Dict[str, Any]] = Field(..., description="List of emotion predictions")
    call_start_time: str = Field(..., description="When the call started (ISO format)")
    call_end_time: str = Field(..., description="When the call ended (ISO format)")
    notes: Optional[str] = Field(None, description="Optional notes about the session")

class Base64ImageRequest(BaseModel):
    image: str = Field(..., description="Base64 encoded image")
    detect_face: bool = Field(True, description="Whether to detect and crop face")

class BatchPredictionRequest(BaseModel):
    images: List[str] = Field(..., description="List of base64 encoded images")
    detect_face: bool = Field(True, description="Whether to detect faces")

class VideoProcessRequest(BaseModel):
    video_path: str = Field(..., description="Path to video file")
    save_output: bool = Field(False, description="Whether to save annotated video")
    output_path: Optional[str] = Field(None, description="Output path for annotated video")

class AnalysisRequest(BaseModel):
    session_id: Optional[str] = None
    start_time: Optional[str] = None
    end_time: Optional[str] = None

class HealthResponse(BaseModel):
    status: str
    is_model_loaded: bool
    model_file_path: str
    device: str
    timestamp: str
    
    model_config = {"protected_namespaces": ()}

# -----------------------
# Startup & Shutdown
# -----------------------
@app.on_event("startup")
async def startup_event():
    """Initialize the emotion detector and MongoDB collections on startup"""
    global detector
    
    # Initialize MongoDB collections
    try:
        await client.admin.command("ping")
        print("✓ MongoDB Connected Successfully")
        await init_collections()
    except Exception as e:
        print(f"✗ MongoDB Connection Failed: {e}")
    
    if not os.path.exists(MODEL_PATH):
        print(f"Warning: Model not found at {MODEL_PATH}")
        print("Please train the model first or update MODEL_PATH")
        return
    
    try:
        detector = EmotionDetector(model_path=MODEL_PATH, device='auto')
        print(f"✓ Model loaded successfully from {MODEL_PATH}")
        print(f"   Device: {detector.device}")
    except Exception as e:
        print(f"✗ Error loading model: {e}")
        detector = None

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    print("✓ Shutting down API...")
    client.close()
    print("✓ MongoDB Connection Closed")

# -----------------------
# Helper Functions
# -----------------------
def decode_base64_image(base64_string: str) -> Image.Image:
    """Decode base64 string to PIL Image"""
    try:
        # Remove data URI prefix if present
        if ',' in base64_string:
            base64_string = base64_string.split(',')[1]
        
        image_data = base64.b64decode(base64_string)
        image = Image.open(io.BytesIO(image_data))
        return image
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid base64 image: {str(e)}")

def save_upload_file(upload_file: UploadFile) -> str:
    """Save uploaded file to temporary location"""
    try:
        suffix = os.path.splitext(upload_file.filename)[1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            shutil.copyfileobj(upload_file.file, tmp)
            return tmp.name
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving file: {str(e)}")

def cleanup_file(file_path: str):
    """Delete temporary file"""
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
    except Exception as e:
        print(f"Warning: Could not delete {file_path}: {e}")

# -----------------------
# API Endpoints
# -----------------------

@app.get("/", tags=["General"])
async def root():
    """Root endpoint"""
    return {
        "message": "Emotion Detection API",
        "version": "1.0.0",
        "endpoints": {
            "predict": "/predict",
            "predict_batch": "/predict/batch",
            "predict_base64": "/predict/base64",
            "model_info": "/model/info",
            "health": "/health",
            "docs": "/docs"
        }
    }

@app.get("/health", response_model=HealthResponse, tags=["General"])
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy" if detector is not None else "model_not_loaded",
        is_model_loaded=detector is not None,
        model_file_path=str(MODEL_PATH),
        device=str(detector.device) if detector else "N/A",
        timestamp=datetime.utcnow().isoformat()
    )

@app.get("/model/info", tags=["Model"])
async def get_model_information():
    if detector is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    info = get_model_info(MODEL_PATH)

    # convert Path objects → string
    for k, v in info.items():
        if isinstance(v, Path):
            info[k] = str(v)

    return JSONResponse(content=info)

@app.post("/predict", response_model=EmotionPredictionResponse, tags=["Prediction"])
async def predict_emotion(
    file: UploadFile = File(...),
    detect_face: bool = True,
    background_tasks: BackgroundTasks = None
):
    """
    Predict emotion from an uploaded image
    
    Args:
        file: Image file (jpg, jpeg, png)
        detect_face: Whether to detect and crop face first
    
    Returns:
        Emotion prediction with probabilities
    """
    if detector is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    # Validate file type
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    # Save uploaded file temporarily
    temp_path = save_upload_file(file)
    
    try:
        # Make prediction
        result = detector.predict(temp_path, detect_face=detect_face)
        
        # Schedule cleanup
        if background_tasks:
            background_tasks.add_task(cleanup_file, temp_path)
        else:
            cleanup_file(temp_path)
        
        return EmotionPredictionResponse(**result)
    
    except Exception as e:
        cleanup_file(temp_path)
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")

@app.post("/predict/base64", response_model=EmotionPredictionResponse, tags=["Prediction"])
async def predict_emotion_base64(request: Base64ImageRequest):
    """
    Predict emotion from a base64 encoded image
    
    Args:
        request: Base64ImageRequest with image data
    
    Returns:
        Emotion prediction with probabilities
    """
    if detector is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    try:
        # Decode image
        image = decode_base64_image(request.image)
        
        # Make prediction
        result = detector.predict(image, detect_face=request.detect_face)
        
        return EmotionPredictionResponse(**result)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")

@app.post("/predict/batch", tags=["Prediction"])
async def predict_emotion_batch(request: BatchPredictionRequest):
    """
    Predict emotions for multiple base64 encoded images
    
    Args:
        request: BatchPredictionRequest with list of images
    
    Returns:
        List of emotion predictions
    """
    if detector is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    if len(request.images) > 50:
        raise HTTPException(status_code=400, detail="Maximum 50 images per batch")
    
    try:
        images = [decode_base64_image(img) for img in request.images]
        results = detector.predict_batch(images, detect_face=request.detect_face)
        
        return JSONResponse(content={
            "total": len(results),
            "predictions": results
        })
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch prediction error: {str(e)}")

@app.post("/predict/url", response_model=EmotionPredictionResponse, tags=["Prediction"])
async def predict_emotion_from_url(
    image_url: str,
    detect_face: bool = True
):
    """
    Predict emotion from an image URL
    
    Args:
        image_url: URL of the image
        detect_face: Whether to detect face
    
    Returns:
        Emotion prediction
    """
    if detector is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    try:
        import requests
        
        # Download image
        response = requests.get(image_url, timeout=10)
        response.raise_for_status()
        
        image = Image.open(io.BytesIO(response.content))
        
        # Make prediction
        result = detector.predict(image, detect_face=detect_face)
        
        return EmotionPredictionResponse(**result)
    
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=400, detail=f"Failed to download image: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")

@app.post("/video/process", tags=["Video"])
async def process_video(
    file: UploadFile = File(...),
    save_output: bool = False,
    background_tasks: BackgroundTasks = None
):
    """
    Process a video file and detect emotions frame by frame
    
    Args:
        file: Video file
        save_output: Whether to save annotated video
    
    Returns:
        Analysis results
    """
    if detector is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    # Validate file type
    if not file.content_type.startswith('video/'):
        raise HTTPException(status_code=400, detail="File must be a video")
    
    # Save uploaded file
    temp_input = save_upload_file(file)
    temp_output = None
    
    try:
        if save_output:
            temp_output = temp_input.replace(os.path.splitext(temp_input)[1], '_annotated.mp4')
        
        # Process video
        results = process_video_file(detector, temp_input, output_path=temp_output, save_json=False)
        
        # Analyze results
        analysis = analyze_emotion_distribution(results)
        emotional_score = calculate_emotional_score(results)
        
        response_data = {
            "total_frames": len(results),
            "analysis": analysis,
            "emotional_score": emotional_score,
            "has_output_video": save_output,
            "frame_sample": results[:10] if len(results) > 10 else results
        }
        
        # Schedule cleanup
        if background_tasks:
            background_tasks.add_task(cleanup_file, temp_input)
            if temp_output:
                background_tasks.add_task(cleanup_file, temp_output)
        else:
            cleanup_file(temp_input)
            if temp_output:
                cleanup_file(temp_output)
        
        return JSONResponse(content=response_data)
    
    except Exception as e:
        cleanup_file(temp_input)
        if temp_output:
            cleanup_file(temp_output)
        raise HTTPException(status_code=500, detail=f"Video processing error: {str(e)}")

@app.post("/analyze/results", tags=["Analysis"])
async def analyze_results(results: List[Dict]):
    """
    Analyze a list of emotion detection results
    
    Args:
        results: List of prediction results
    
    Returns:
        Statistical analysis
    """
    try:
        analysis = analyze_emotion_distribution(results)
        emotional_score = calculate_emotional_score(results)
        
        return JSONResponse(content={
            "analysis": analysis,
            "emotional_score": emotional_score
        })
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis error: {str(e)}")

@app.get("/emotions/list", tags=["Reference"])
async def list_emotions():
    """Get list of supported emotions"""
    from models.emotion_system import EMOTION_CLASSES
    
    return JSONResponse(content={
        "emotions": EMOTION_CLASSES,
        "count": len(EMOTION_CLASSES),
        "descriptions": {
            "Anger": "Angry, irritated, or frustrated expression",
            "Confused": "Puzzled or uncertain expression",
            "Excited": "Enthusiastic or energetic expression",
            "Fear": "Scared or anxious expression",
            "Happy": "Joyful or pleased expression",
            "Sadness": "Sad or sorrowful expression",
            "Surprised": "Shocked or amazed expression",
            "Thaughtful": "Contemplative or pensive expression"
        }
    })

@app.post("/predictions/save", tags=["Prediction"])
async def save_predictions_to_database(request: SavePredictionsRequest):
    """
    Save emotion predictions to the database for a session
    
    Called when a call ends to store all predictions made during the session
    
    Args:
        request: SavePredictionsRequest with session info and predictions
    
    Returns:
        Confirmation with prediction count and analysis
    """
    try:
        db = client.HealthDB
        
        # Validate session exists
        sessions_col = db["sessions"]
        # Query by session_id field instead of _id since session_id is the channel name
        session = await sessions_col.find_one({"session_id": request.session_id})
        
        if not session:
            # If not found, try creating a new session record
            print(f"⚠️ Session {request.session_id} not found, creating new record...")
            session = {
                "session_id": request.session_id,
                "created_at": datetime.utcnow().isoformat(),
                "emotions_analyzed": False
            }
        
        # Create emotion record with predictions
        emotion_record = {
            "session_id": request.session_id,
            "doctor_id": request.doctor_id,
            "patient_id": request.patient_id,
            "predictions": request.predictions,
            "call_start_time": request.call_start_time,
            "call_end_time": request.call_end_time,
            "notes": request.notes,
            "saved_timestamp": datetime.utcnow().isoformat(),
            "prediction_count": len(request.predictions)
        }
        
        # Save to emotions collection
        emotions_col = db["emotion_predictions"]
        result = await emotions_col.insert_one(emotion_record)
        
        # Calculate emotion statistics
        emotions_list = [p.get("emotion", "Unknown") for p in request.predictions]
        emotion_counts = {}
        for emotion in emotions_list:
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
        
        # Calculate average confidence
        confidences = [p.get("confidence", 0) for p in request.predictions if "confidence" in p]
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0
        
        # Get dominant emotion
        dominant_emotion = max(emotion_counts.items(), key=lambda x: x[1])[0] if emotion_counts else "Unknown"
        
        # Update session with emotion data
        await sessions_col.update_one(
            {"session_id": request.session_id},
            {
                "$set": {
                    "emotions_analyzed": True,
                    "emotion_record_id": str(result.inserted_id),
                    "dominant_emotion": dominant_emotion,
                    "emotion_distribution": emotion_counts,
                    "average_confidence": avg_confidence,
                    "total_predictions": len(request.predictions),
                    "last_updated": datetime.utcnow().isoformat()
                }
            }
        )
        
        print(f"\n✅ [EMOTION ANALYSIS SAVED]")
        print(f"   Session ID: {request.session_id}")
        print(f"   Total predictions: {len(request.predictions)}")
        print(f"   Dominant emotion: {dominant_emotion}")
        print(f"   Average confidence: {avg_confidence:.2f}")
        print(f"   Emotion distribution: {emotion_counts}")
        print(f"   Stored with ID: {result.inserted_id}\n")
        
        return JSONResponse(content={
            "status": "success",
            "message": "Emotion predictions saved to database",
            "record_id": str(result.inserted_id),
            "session_id": request.session_id,
            "prediction_count": len(request.predictions),
            "dominant_emotion": dominant_emotion,
            "emotion_distribution": emotion_counts,
            "average_confidence": round(avg_confidence, 4),
            "timestamp": datetime.utcnow().isoformat()
        })
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error saving predictions: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error saving predictions: {str(e)}")

@app.get("/{session_id}/predictions")
async def get_saved_predictions(session_id: str):
    """
    Get saved emotion predictions for a session
    (Reads from emotion_predictions collection)
    """
    try:
        db = client.HealthDB
        emotions_col = db["emotion_predictions"]

        # Find latest prediction record for session
        record = await emotions_col.find_one(
            {"session_id": session_id},
            sort=[("saved_timestamp", -1)]
        )

        if not record:
            raise HTTPException(status_code=404, detail="No predictions found for this session")

        predictions = record.get("predictions", [])

        # Build emotion distribution
        emotion_distribution = {}
        confidences = []

        for p in predictions:
            emotion = p.get("emotion", "Unknown")
            emotion_distribution[emotion] = emotion_distribution.get(emotion, 0) + 1

            if "confidence" in p:
                confidences.append(p["confidence"])

        dominant_emotion = (
            max(emotion_distribution, key=emotion_distribution.get)
            if emotion_distribution else None
        )

        avg_confidence = (
            sum(confidences) / len(confidences)
            if confidences else 0
        )

        return {
            "session_id": session_id,
            "total_predictions": len(predictions),
            "dominant_emotion": dominant_emotion,
            "emotion_distribution": emotion_distribution,
            "average_confidence": round(avg_confidence, 4),
            "call_start_time": record.get("call_start_time"),
            "call_end_time": record.get("call_end_time"),
            "predictions": predictions
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving predictions: {str(e)}"
        )

# -----------------------
# Error Handlers
# -----------------------
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "status_code": exc.status_code,
            "timestamp": datetime.utcnow().isoformat()
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc),
            "timestamp": datetime.utcnow().isoformat()
        }
    )

# -----------------------
# Router for modular usage
# -----------------------
from fastapi import APIRouter
from api import doctor_routes, session_routes, patient_routes

# Include routers for doctor, patient, and session management
app.include_router(patient_routes.router, prefix="/api/patients", tags=["Patient Management"])
app.include_router(doctor_routes.router, prefix="/api/doctors", tags=["Doctor Management"])
app.include_router(session_routes.router, prefix="/api/sessions", tags=["Session Management"])

# Create router and manually register all paths
router = APIRouter(prefix="")

# Attach all endpoints to router
router.include_router(app.router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)