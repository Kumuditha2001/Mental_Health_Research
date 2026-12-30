"""
Doctor Routes

Provides RESTful endpoints for doctor management and sessions:

Doctor Management:
- Create doctor profile
- Get doctor information
- Update doctor profile
- List all doctors
- Delete doctor
- Authenticate doctor

User Session Management (User Side):
- Create session from user side
- Upload session frames/images
- Update session status (pending to completed)

Doctor Dashboard (Doctor Side):
- Get real-time user state predictions
- Load all sessions for doctor with user details
- Get session statistics (total, pending, completed)
- Fetch all patients for doctor

Endpoints:
Authentication:
- POST /doctor/register - Register new doctor
- POST /doctor/login - Authenticate doctor

Doctor Info:
- GET /{doctor_id} - Get doctor details
- PUT /update/{doctor_id} - Update doctor profile
- GET / - List all doctors
- DELETE /doctor/softDelete/{doctor_id} - Delete doctor profile
- GET /stats/count - Get total doctor count

User Sessions (User Side):
- POST /session/create - Create session from user side
- POST /session/frames-upload/{session_id} - Upload frames and predictions
- POST /session/complete-status - Update session status to completed

Doctor Dashboard (Doctor Side):
- GET /realtime-predictions/{doctor_id} - Get real-time emotion predictions
- GET /sessions/{doctor_id} - Load all sessions with user details
- GET /stats/sessions/{doctor_id} - Get session statistics
- GET /patients/{doctor_id} - Get all patients for doctor
"""

from fastapi import APIRouter, HTTPException, Body, Query, File, UploadFile
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime
from bson import ObjectId
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.mongodb import database

# -----------------------
# Pydantic Models
# -----------------------
class DoctorBase(BaseModel):
    """Base doctor information"""
    full_name: str = Field(..., min_length=2, description="Full name of doctor")
    email: EmailStr = Field(..., description="Email address")
    specialization: str = Field(..., description="Medical specialization")
    license_number: str = Field(..., description="Medical license number")
    phone: str = Field(..., description="Contact phone number")
    clinic_address: Optional[str] = Field(None, description="Clinic address")
    experience_years: int = Field(ge=0, description="Years of experience")


class DoctorCreate(DoctorBase):
    """Doctor creation request"""
    password: str = Field(..., min_length=6, description="Password for authentication")


class DoctorUpdate(BaseModel):
    """Doctor update request"""
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    specialization: Optional[str] = None
    phone: Optional[str] = None
    clinic_address: Optional[str] = None
    experience_years: Optional[int] = None


class DoctorResponse(DoctorBase):
    """Doctor response model"""
    id: str = Field(alias="_id")
    created_at: str
    updated_at: str
    is_active: bool

    class Config:
        populate_by_name = True


class DoctorLoginRequest(BaseModel):
    """Doctor login request"""
    email: EmailStr = Field(..., description="Email address")
    password: str = Field(..., description="Password")


class DoctorLoginResponse(BaseModel):
    """Doctor login response"""
    success: bool
    message: str
    doctor_id: Optional[str] = None
    email: Optional[str] = None
    doctor_name: Optional[str] = None  # full name of the doctor


class DoctorListResponse(BaseModel):
    """List of doctors response"""
    total: int
    doctors: List[DoctorResponse]


# Session Management Models
class SessionCreateFromUser(BaseModel):
    """User-initiated session creation"""
    user_id: str = Field(..., description="Patient/User ID")
    session_id: str = Field(..., description="Session ID")
    doctor_id: str = Field(..., description="Doctor ID")


class SessionStatusUpdate(BaseModel):
    """Update session status"""
    session_id: str = Field(..., description="Session ID")
    status: str = Field(..., description="New status (pending, completed, cancelled, etc.)")
    notes: Optional[str] = None


class UserSessionDetail(BaseModel):
    """User session detail for doctor view"""
    session_id: str
    user_name: str
    user_id: str
    session_date: str
    session_duration: int
    is_past_or_upcoming: str  # "past" or "upcoming"
    has_predictions: bool  # Check if data in userStateTable
    status: str


class DoctorSessionsResponse(BaseModel):
    """List of sessions for a doctor"""
    total: int
    sessions: List[UserSessionDetail]


class DoctorSessionStats(BaseModel):
    """Doctor session statistics"""
    doctor_id: str
    total_sessions: int
    pending_sessions: int
    completed_sessions: int
    session_details: Optional[List[UserSessionDetail]] = []


class DoctorPatientResponse(BaseModel):
    """Patient information for doctor"""
    patient_id: str
    user_name: str
    email: Optional[str] = None
    total_sessions: int


class DoctorPatientsListResponse(BaseModel):
    """List of patients for a doctor"""
    doctor_id: str
    total_patients: int
    patients: List[DoctorPatientResponse]


class RealTimePrediction(BaseModel):
    """Real-time user state prediction"""
    user_id: str
    prediction: str  # Emotion/state prediction
    confidence: float
    timestamp: str


class RealTimePredictionsResponse(BaseModel):
    """Real-time predictions for doctor"""
    doctor_id: str
    current_predictions: List[RealTimePrediction] = []


# -----------------------
# Router Setup
# -----------------------
router = APIRouter(prefix="", tags=["Doctor Management"])


# -----------------------
# Helper Functions
# -----------------------
def doctor_helper(doctor) -> dict:
    """Convert MongoDB doctor document to response format"""
    return {
        "_id": str(doctor["_id"]),
        "full_name": doctor.get("full_name"),
        "email": doctor.get("email"),
        "specialization": doctor.get("specialization"),
        "license_number": doctor.get("license_number"),
        "phone": doctor.get("phone"),
        "clinic_address": doctor.get("clinic_address"),
        "experience_years": doctor.get("experience_years"),
        "created_at": doctor.get("created_at"),
        "updated_at": doctor.get("updated_at"),
        "is_active": doctor.get("is_active", True),
    }


# -----------------------
# API Endpoints
# -----------------------

@router.post("/doctor/register", response_model=DoctorResponse, status_code=201)
async def register_doctor(doctor: DoctorCreate = Body(...)):
    """
    Register a new doctor
    
    Args:
        doctor: Doctor information (name, email, specialization, etc.)
    
    Returns:
        Newly created doctor information
    """
    # Check if doctor already exists
    existing_doctor = await database["doctors"].find_one({"email": doctor.email})
    if existing_doctor:
        raise HTTPException(
            status_code=400,
            detail="Doctor with this email already exists"
        )
    
    try:
        doctor_dict = doctor.dict()
        
        # Add timestamps
        now = datetime.utcnow().isoformat()
        doctor_dict.update({
            "created_at": now,
            "updated_at": now,
            "is_active": True
        })
        
        # Insert into database
        result = await database["doctors"].insert_one(doctor_dict)
        
        # Fetch and return the created doctor
        created_doctor = await database["doctors"].find_one({"_id": result.inserted_id})
        
        return DoctorResponse(**doctor_helper(created_doctor))
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error registering doctor: {str(e)}"
        )


@router.post("/doctor/login", response_model=DoctorLoginResponse)
async def login_doctor(credentials: DoctorLoginRequest = Body(...)):
    """
    Authenticate doctor with email and password
    
    Args:
        credentials: Email and password
    
    Returns:
        Login status and doctor information if successful
    """
    try:
        doctor = await database["doctors"].find_one({"email": credentials.email})
        
        if not doctor:
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )
        
        # Simple password check (In production, use proper hashing like bcrypt)
        # TODO: Implement bcrypt password hashing
        if doctor.get("password") != credentials.password:
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )
        
        if not doctor.get("is_active", True):
            raise HTTPException(
                status_code=403,
                detail="Doctor account is inactive"
            )
        
        return DoctorLoginResponse(
            success=True,
            message="Login successful",
            doctor_id=str(doctor["_id"]),
            email=doctor["email"],
            doctor_name=doctor.get("full_name")
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Login error: {str(e)}"
        )


@router.get("/getAll/{doctor_id}", response_model=DoctorResponse)
async def get_doctor(doctor_id: str):
    """
    Get doctor information by ID
    
    Args:
        doctor_id: MongoDB ObjectId of the doctor
    
    Returns:
        Doctor information
    """
    try:
        doctor = await database["doctors"].find_one({"_id": ObjectId(doctor_id)})
        
        if not doctor:
            raise HTTPException(
                status_code=404,
                detail="Doctor not found"
            )
        
        return DoctorResponse(**doctor_helper(doctor))
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid doctor ID or database error: {str(e)}"
        )


@router.get("/getList", response_model=DoctorListResponse)
async def list_doctors(
    skip: int = Query(0, ge=0, description="Number of doctors to skip"),
    limit: int = Query(10, ge=1, le=100, description="Maximum number of doctors to return"),
    active_only: bool = Query(True, description="Show only active doctors")
):
    """
    List all doctors with pagination
    
    Args:
        skip: Number of records to skip
        limit: Maximum number of records to return
        active_only: Filter by active status
    
    Returns:
        List of doctors
    """
    try:
        query = {"is_active": True} if active_only else {}
        
        total = await database["doctors"].count_documents(query)
        doctors = await database["doctors"].find(query).skip(skip).limit(limit).to_list(length=limit)
        
        doctor_list = [DoctorResponse(**doctor_helper(doc)) for doc in doctors]
        
        return DoctorListResponse(total=total, doctors=doctor_list)
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error listing doctors: {str(e)}"
        )


@router.put("/update/{doctor_id}", response_model=DoctorResponse)
async def update_doctor(
    doctor_id: str,
    doctor_update: DoctorUpdate = Body(...)
):
    """
    Update doctor profile
    
    Args:
        doctor_id: MongoDB ObjectId of the doctor
        doctor_update: Fields to update
    
    Returns:
        Updated doctor information
    """
    try:
        # Prepare update data
        update_data = doctor_update.dict(exclude_unset=True)
        
        if not update_data:
            raise HTTPException(
                status_code=400,
                detail="No fields to update"
            )
        
        # Add updated timestamp
        update_data["updated_at"] = datetime.utcnow().isoformat()
        
        # Check if email is being updated and if it's already taken
        if "email" in update_data:
            existing = await database["doctors"].find_one({
                "email": update_data["email"],
                "_id": {"$ne": ObjectId(doctor_id)}
            })
            if existing:
                raise HTTPException(
                    status_code=400,
                    detail="Email already in use by another doctor"
                )
        
        # Update document
        result = await database["doctors"].find_one_and_update(
            {"_id": ObjectId(doctor_id)},
            {"$set": update_data},
            return_document=True
        )
        
        if not result:
            raise HTTPException(
                status_code=404,
                detail="Doctor not found"
            )
        
        return DoctorResponse(**doctor_helper(result))
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Error updating doctor: {str(e)}"
        )


@router.delete("/doctor/softDelete/{doctor_id}", status_code=204)
async def delete_doctor(doctor_id: str):
    """
    Soft delete a doctor (mark as inactive)
    
    Args:
        doctor_id: MongoDB ObjectId of the doctor
    """
    try:
        result = await database["doctors"].find_one_and_update(
            {"_id": ObjectId(doctor_id)},
            {
                "$set": {
                    "is_active": False,
                    "updated_at": datetime.utcnow().isoformat()
                }
            }
        )
        
        if not result:
            raise HTTPException(
                status_code=404,
                detail="Doctor not found"
            )
        
        return None
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Error deleting doctor: {str(e)}"
        )


@router.get("/stats/count")
async def get_doctor_count():
    """Get total count of active doctors"""
    try:
        total = await database["doctors"].count_documents({"is_active": True})
        return {"total_doctors": total}
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error getting doctor count: {str(e)}"
        )



@router.post("/session/frames-upload/{session_id}")
async def upload_session_frames(session_id: str, files: List[UploadFile] = None):
    """
    Upload frames (images) and predictions to session
    Note: This endpoint accepts frames and stores them
    Predictions are processed by backend service (no separate endpoint needed)
    
    Args:
        session_id: Session ID (MongoDB ObjectId)
        files: List of image files
    
    Returns:
        Confirmation of frame upload
    """
    try:
        if not files:
            raise HTTPException(status_code=400, detail="No files provided")
        
        # Store frame metadata
        frames_data = []
        for file in files:
            frames_data.append({
                "filename": file.filename,
                "upload_time": datetime.utcnow().isoformat(),
                "size": file.size
            })
        
        # Update session with frames using ObjectId
        await database["sessions"].update_one(
            {"_id": ObjectId(session_id)},
            {
                "$push": {"frames": {"$each": frames_data}},
                "$set": {"updated_at": datetime.utcnow().isoformat()}
            }
        )
        
        return {
            "success": True,
            "message": f"Uploaded {len(files)} frames",
            "frames_count": len(frames_data)
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error uploading frames: {str(e)}"
        )


@router.post("/session/complete-status")
async def update_session_status_complete(status_update: SessionStatusUpdate = Body(...)):
    """
    Update session status from pending to completed after end session
    Used after session ends to mark as complete
    
    Args:
        status_update: Session ID and new status
    
    Returns:
        Updated session information
    """
    try:
        update_data = {
            "status": status_update.status,
            "updated_at": datetime.utcnow().isoformat()
        }
        
        if status_update.notes:
            update_data["completion_notes"] = status_update.notes
        
        # If status is completed, add completion timestamp
        if status_update.status.lower() == "completed":
            update_data["completed_at"] = datetime.utcnow().isoformat()
        
        result = await database["sessions"].find_one_and_update(
            {"_id": ObjectId(status_update.session_id)},
            {"$set": update_data},
            return_document=True
        )
        
        if not result:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return {
            "success": True,
            "message": f"Session status updated to {status_update.status}",
            "session_id": status_update.session_id
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error updating session status: {str(e)}"
        )


# ========================
# DOCTOR DASHBOARD ENDPOINTS
# ========================

@router.get("/realtime-predictions/{doctor_id}", response_model=RealTimePredictionsResponse)
async def get_realtime_predictions(doctor_id: str):
    """
    Get real-time user state predictions for doctor
    (Predictions from Ashan's emotion detection model)
    
    Args:
        doctor_id: Doctor ID
    
    Returns:
        Real-time predictions for active sessions
    """
    try:
        # Find all active sessions for this doctor
        sessions = await database["sessions"].find({
            "doctor_id": doctor_id,
            "status": "pending"
        }).to_list(length=None)
        
        current_predictions = []
        
        for session in sessions:
            # Get user state predictions from emotions array
            emotions = session.get("emotions", [])
            
            for emotion_rec in emotions:
                current_predictions.append(
                    RealTimePrediction(
                        user_id=session.get("patient_id"),
                        prediction=emotion_rec.get("emotion", "Unknown"),
                        confidence=emotion_rec.get("confidence", 0.0),
                        timestamp=emotion_rec.get("timestamp", datetime.utcnow().isoformat())
                    )
                )
        
        return RealTimePredictionsResponse(
            doctor_id=doctor_id,
            current_predictions=current_predictions
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching real-time predictions: {str(e)}"
        )


@router.get("/sessions/{doctor_id}", response_model=DoctorSessionsResponse)
async def load_doctor_sessions(doctor_id: str):
    """
    Load all sessions for a doctor with user details
    Returns: datetime, username, sessiontime, isPastOrUpcoming
    
    Args:
        doctor_id: Doctor ID
    
    Returns:
        All sessions with user information
    """
    try:
        current_time = datetime.utcnow().isoformat()
        
        # Find all sessions for this doctor
        sessions = await database["sessions"].find({
            "doctor_id": doctor_id
        }).to_list(length=None)
        
        session_details = []
        
        for session in sessions:
            # Get user/patient information
            user = await database["patients"].find_one(
                {"_id": ObjectId(session.get("patient_id"))}
            )
            
            user_name = user.get("first_name", "Unknown") if user else "Unknown"
            session_date = session.get("session_date", "")
            
            # Check if has emotion records
            has_predictions = len(session.get("emotions", [])) > 0
            
            # Determine if past or upcoming
            is_past_or_upcoming = "past" if session_date < current_time else "upcoming"
            
            session_details.append(
                UserSessionDetail(
                    session_id=str(session.get("_id")),
                    user_name=session.get("patient_name", user_name),
                    user_id=str(session.get("patient_id", "unknown")),
                    session_date=session_date,
                    session_duration=session.get("duration_minutes", 0),
                    is_past_or_upcoming=is_past_or_upcoming,
                    has_predictions=has_predictions,
                    status=session.get("status", "pending")
                )
            )
        
        # Sort: upcoming first, then past
        session_details.sort(key=lambda x: (x.is_past_or_upcoming == "past", x.session_date))
        
        return DoctorSessionsResponse(
            total=len(session_details),
            sessions=session_details
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error loading doctor sessions: {str(e)}"
        )


@router.get("/stats/sessions/{doctor_id}", response_model=DoctorSessionStats)
async def get_doctor_session_statistics(doctor_id: str):
    """
    Get session statistics for a doctor
    Returns: Total sessions count, Pending sessions count, All session details
    
    Args:
        doctor_id: Doctor ID
    
    Returns:
        Session statistics and details
    """
    try:
        # Get all sessions
        all_sessions = await database["sessions"].find({
            "doctor_id": doctor_id
        }).to_list(length=None)
        
        # Count by status
        total_sessions = len(all_sessions)
        pending_sessions = sum(1 for s in all_sessions if s.get("status") == "pending")
        completed_sessions = sum(1 for s in all_sessions if s.get("status") == "completed")
        
        # Get session details
        current_time = datetime.utcnow().isoformat()
        session_details = []
        
        for session in all_sessions:
            user = await database["patients"].find_one(
                {"_id": ObjectId(session.get("patient_id"))}
            )
            
            user_name = user.get("first_name", "Unknown") if user else "Unknown"
            session_date = session.get("session_date", "")
            has_predictions = len(session.get("emotions", [])) > 0
            is_past_or_upcoming = "past" if session_date < current_time else "upcoming"
            
            session_details.append(
                UserSessionDetail(
                    session_id=str(session.get("_id")),
                    user_name=session.get("patient_name", user_name),
                    user_id=str(session.get("patient_id", "unknown")),
                    session_date=session_date,
                    session_duration=session.get("duration_minutes", 0),
                    is_past_or_upcoming=is_past_or_upcoming,
                    has_predictions=has_predictions,
                    status=session.get("status", "pending")
                )
            )
        
        return DoctorSessionStats(
            doctor_id=doctor_id,
            total_sessions=total_sessions,
            pending_sessions=pending_sessions,
            completed_sessions=completed_sessions,
            session_details=session_details
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error getting session statistics: {str(e)}"
        )


@router.get("/patients/{doctor_id}", response_model=DoctorPatientsListResponse)
async def get_doctor_patients(doctor_id: str):
    """
    Fetch all patients/users assigned to a doctor
    
    Args:
        doctor_id: Doctor ID
    
    Returns:
        List of patients for the doctor
    """
    try:
        # Find all unique patients from doctor's sessions
        sessions = await database["sessions"].find({
            "doctor_id": doctor_id
        }).to_list(length=None)
        
        unique_patient_ids = set()
        for session in sessions:
            if "patient_id" in session:
                unique_patient_ids.add(session["patient_id"])
        
        patients_list = []
        
        for patient_id in unique_patient_ids:
            # Get patient details
            patient = await database["patients"].find_one(
                {"_id": ObjectId(patient_id)}
            )
            
            if patient:
                # Count sessions for this patient with this doctor
                patient_sessions_count = sum(
                    1 for s in sessions if s.get("patient_id") == patient_id
                )
                
                patients_list.append(
                    DoctorPatientResponse(
                        patient_id=patient_id,
                        user_name=patient.get("first_name", "Unknown"),
                        email=patient.get("email"),
                        total_sessions=patient_sessions_count
                    )
                )
        
        return DoctorPatientsListResponse(
            doctor_id=doctor_id,
            total_patients=len(patients_list),
            patients=patients_list
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching doctor patients: {str(e)}"
        )