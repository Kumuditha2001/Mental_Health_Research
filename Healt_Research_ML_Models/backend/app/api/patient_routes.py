"""
Patient Routes

Provides RESTful endpoints for patient/user management and authentication:

Authentication:
- POST /register - Register new patient
- POST /login - Authenticate patient

Patient Management:
- GET /{patient_id} - Get patient details
- PUT /update/{patient_id} - Update patient profile
- GET / - List all patients
- DELETE /softDelete/{patient_id} - Delete patient (soft delete)
- POST /change-password/{patient_id} - Change patient password

Patient Dashboard:
- GET /dashboard/{patient_id} - Get patient dashboard info
- GET /sessions/{patient_id} - Get all sessions for patient (past and upcoming)
- GET /stats/{patient_id} - Get patient account statistics

Additional Features:
- GET /search - Search patients by name/email
- POST /recovery/reset-password - Reset password via email
- GET /profile/{patient_id} - Get complete patient profile with sessions
"""

from fastapi import APIRouter, HTTPException, Body, Query
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from bson import ObjectId
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.mongodb import database

# -----------------------
# Pydantic Models
# -----------------------
class PatientBase(BaseModel):
    """Base patient information"""
    first_name: str = Field(..., min_length=2, description="First name")
    last_name: str = Field(..., min_length=2, description="Last name")
    email: EmailStr = Field(..., description="Email address")
    phone: Optional[str] = Field(None, description="Contact phone number")
    date_of_birth: Optional[str] = Field(None, description="Date of birth (YYYY-MM-DD)")
    gender: Optional[str] = Field(None, description="Gender (Male/Female/Other)")
    address: Optional[str] = Field(None, description="Residential address")
    emergency_contact: Optional[str] = Field(None, description="Emergency contact")
    medical_history: Optional[str] = Field(None, description="Brief medical history")


class PatientCreate(PatientBase):
    """Patient registration request"""
    password: str = Field(..., min_length=6, description="Password for account")
    confirm_password: str = Field(..., min_length=6, description="Confirm password")


class PatientUpdate(BaseModel):
    """Patient update request"""
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    date_of_birth: Optional[str] = None
    gender: Optional[str] = None
    address: Optional[str] = None
    emergency_contact: Optional[str] = None
    medical_history: Optional[str] = None


class PatientResponse(PatientBase):
    """Patient response model"""
    id: str = Field(alias="_id")
    created_at: str
    updated_at: str
    is_active: bool
    assigned_doctors: List[str] = []

    class Config:
        populate_by_name = True


class PatientLoginRequest(BaseModel):
    """Patient login request"""
    email: EmailStr = Field(..., description="Email address")
    password: str = Field(..., description="Password")


class PatientLoginResponse(BaseModel):
    """Patient login response"""
    success: bool
    message: str
    patient_id: Optional[str] = None
    first_name: Optional[str] = None
    email: Optional[str] = None
    age: Optional[int] = None
    has_assigned_doctors: Optional[bool] = None


class PatientRegisterResponse(BaseModel):
    """Patient registration response"""
    success: bool
    message: str
    patient_id: Optional[str] = None
    email: Optional[str] = None


class PasswordChangeRequest(BaseModel):
    """Password change request"""
    old_password: str = Field(..., description="Current password")
    new_password: str = Field(..., min_length=6, description="New password")
    confirm_password: str = Field(..., min_length=6, description="Confirm new password")


class PatientListResponse(BaseModel):
    """List of patients response"""
    total: int
    patients: List[PatientResponse]


class PatientSessionInfo(BaseModel):
    """Patient session information"""
    session_id: str
    doctor_name: str
    doctor_id: str
    session_date: str
    session_status: str  # pending, completed, cancelled
    duration_minutes: int
    emotion_summary: Optional[Dict] = None
    is_upcoming: bool


class PatientSessionsResponse(BaseModel):
    """Patient's sessions response"""
    patient_id: str
    total_sessions: int
    upcoming_sessions: int
    completed_sessions: int
    sessions: List[PatientSessionInfo]


class PatientDashboardResponse(BaseModel):
    """Patient dashboard information"""
    patient_id: str
    full_name: str
    email: str
    next_appointment: Optional[PatientSessionInfo] = None
    assigned_doctors_count: int
    completed_sessions: int
    pending_sessions: int
    total_emotional_records: int
    last_session_date: Optional[str] = None
    member_since: str


class PatientStatsResponse(BaseModel):
    """Patient account statistics"""
    patient_id: str
    total_sessions: int
    completed_sessions: int
    pending_sessions: int
    cancelled_sessions: int
    assigned_doctors: int
    total_emotions_detected: int
    registration_date: str
    last_activity_date: Optional[str] = None


class PatientSearchResponse(BaseModel):
    """Search results for patients"""
    total_results: int
    patients: List[PatientResponse]


class PatientProfileResponse(BaseModel):
    """Complete patient profile with sessions"""
    patient_info: PatientResponse
    upcoming_sessions: List[PatientSessionInfo]
    past_sessions: List[PatientSessionInfo]
    assigned_doctors: List[Dict[str, Any]]
    account_stats: PatientStatsResponse


# -----------------------
# Router Setup
# -----------------------
router = APIRouter(prefix="", tags=["Patient Management"])


# -----------------------
# Helper Functions
# -----------------------
def patient_helper(patient) -> dict:
    """Convert MongoDB patient document to response format"""
    return {
        "_id": str(patient["_id"]),
        "first_name": patient.get("first_name"),
        "last_name": patient.get("last_name"),
        "email": patient.get("email"),
        "phone": patient.get("phone"),
        "date_of_birth": patient.get("date_of_birth"),
        "gender": patient.get("gender"),
        "address": patient.get("address"),
        "emergency_contact": patient.get("emergency_contact"),
        "medical_history": patient.get("medical_history"),
        "created_at": patient.get("created_at"),
        "updated_at": patient.get("updated_at"),
        "is_active": patient.get("is_active", True),
        "assigned_doctors": patient.get("assigned_doctors", []),
    }


async def validate_password_match(password: str, confirm_password: str):
    """Validate that passwords match"""
    if password != confirm_password:
        raise HTTPException(
            status_code=400,
            detail="Passwords do not match"
        )


# -----------------------
# Authentication Endpoints
# -----------------------

@router.post("/register", response_model=PatientRegisterResponse, status_code=201, tags=["Authentication"])
async def register_patient(patient: PatientCreate = Body(...)):
    """
    Register a new patient account
    
    Args:
        patient: Patient registration information
    
    Returns:
        Confirmation of successful registration with patient ID
    """
    # Validate password match
    if patient.password != patient.confirm_password:
        raise HTTPException(
            status_code=400,
            detail="Passwords do not match"
        )
    
    # Check if email already exists
    existing_patient = await database["patients"].find_one({"email": patient.email})
    if existing_patient:
        raise HTTPException(
            status_code=400,
            detail="Patient with this email already exists"
        )
    
    try:
        patient_dict = patient.dict(exclude={"confirm_password"})
        
        # Add timestamps and default values
        now = datetime.utcnow().isoformat()
        patient_dict.update({
            "created_at": now,
            "updated_at": now,
            "is_active": True,
            "assigned_doctors": []  # Will be populated when assigned to doctors
        })
        
        # Insert into database
        result = await database["patients"].insert_one(patient_dict)
        
        return PatientRegisterResponse(
            success=True,
            message="Patient registered successfully",
            patient_id=str(result.inserted_id),
            email=patient.email
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error registering patient: {str(e)}"
        )


@router.post("/login", response_model=PatientLoginResponse, tags=["Authentication"])
async def login_patient(credentials: PatientLoginRequest = Body(...)):
    """
    Authenticate patient with email and password
    
    Args:
        credentials: Email and password
    
    Returns:
        Login status and patient information if successful
    """
    try:
        patient = await database["patients"].find_one({"email": credentials.email})
        
        if not patient:
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )
        
        # Simple password check (In production, use bcrypt)
        # TODO: Implement bcrypt password hashing
        if patient.get("password") != credentials.password:
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )
        
        if not patient.get("is_active", True):
            raise HTTPException(
                status_code=403,
                detail="Patient account is inactive"
            )
        
        assigned_doctors = patient.get("assigned_doctors", [])
        
        # Calculate age from date of birth
        age = None
        dob_str = patient.get("date_of_birth")
        if dob_str:
            try:
                dob = datetime.strptime(dob_str, "%Y-%m-%d").date()
                today = date.today()
                age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
            except (ValueError, TypeError):
                age = None
        
        return PatientLoginResponse(
            success=True,
            message="Login successful",
            patient_id=str(patient["_id"]),
            first_name=patient.get("first_name"),
            email=patient["email"],
            age=age,
            has_assigned_doctors=len(assigned_doctors) > 0
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Login error: {str(e)}"
        )


# -----------------------
# Patient Management Endpoints
# -----------------------

@router.get("/{patient_id}", response_model=PatientResponse, tags=["Patient Management"])
async def get_patient(patient_id: str):
    """
    Get patient information by ID
    
    Args:
        patient_id: MongoDB ObjectId of the patient
    
    Returns:
        Patient information
    """
    try:
        patient = await database["patients"].find_one({"_id": ObjectId(patient_id)})
        
        if not patient:
            raise HTTPException(
                status_code=404,
                detail="Patient not found"
            )
        
        return PatientResponse(**patient_helper(patient))
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid patient ID or database error: {str(e)}"
        )


@router.get("/", response_model=PatientListResponse, tags=["Patient Management"])
async def list_patients(
    skip: int = Query(0, ge=0, description="Number of patients to skip"),
    limit: int = Query(10, ge=1, le=100, description="Maximum number of patients to return"),
    active_only: bool = Query(True, description="Show only active patients")
):
    """
    List all patients with pagination
    
    Args:
        skip: Number of records to skip
        limit: Maximum number of records to return
        active_only: Filter by active status
    
    Returns:
        List of patients
    """
    try:
        query = {"is_active": True} if active_only else {}
        
        total = await database["patients"].count_documents(query)
        patients = await database["patients"].find(query).skip(skip).limit(limit).to_list(length=limit)
        
        patient_list = [PatientResponse(**patient_helper(p)) for p in patients]
        
        return PatientListResponse(total=total, patients=patient_list)
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error listing patients: {str(e)}"
        )


@router.put("/update/{patient_id}", response_model=PatientResponse, tags=["Patient Management"])
async def update_patient(
    patient_id: str,
    patient_update: PatientUpdate = Body(...)
):
    """
    Update patient profile information
    
    Args:
        patient_id: MongoDB ObjectId of the patient
        patient_update: Fields to update
    
    Returns:
        Updated patient information
    """
    try:
        # Prepare update data
        update_data = patient_update.dict(exclude_unset=True)
        
        if not update_data:
            raise HTTPException(
                status_code=400,
                detail="No fields to update"
            )
        
        # Add updated timestamp
        update_data["updated_at"] = datetime.utcnow().isoformat()
        
        # Check if email is being updated and if it's already taken
        if "email" in update_data:
            existing = await database["patients"].find_one({
                "email": update_data["email"],
                "_id": {"$ne": ObjectId(patient_id)}
            })
            if existing:
                raise HTTPException(
                    status_code=400,
                    detail="Email already in use by another patient"
                )
        
        # Update document
        result = await database["patients"].find_one_and_update(
            {"_id": ObjectId(patient_id)},
            {"$set": update_data},
            return_document=True
        )
        
        if not result:
            raise HTTPException(
                status_code=404,
                detail="Patient not found"
            )
        
        return PatientResponse(**patient_helper(result))
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Error updating patient: {str(e)}"
        )


@router.delete("/softDelete/{patient_id}", status_code=204, tags=["Patient Management"])
async def delete_patient(patient_id: str):
    """
    Soft delete a patient account (mark as inactive)
    
    Args:
        patient_id: MongoDB ObjectId of the patient
    """
    try:
        result = await database["patients"].find_one_and_update(
            {"_id": ObjectId(patient_id)},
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
                detail="Patient not found"
            )
        
        return None
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Error deleting patient: {str(e)}"
        )


@router.post("/change-password/{patient_id}", tags=["Patient Management"])
async def change_password(
    patient_id: str,
    password_request: PasswordChangeRequest = Body(...)
):
    """
    Change patient password
    
    Args:
        patient_id: Patient ID
        password_request: Old password and new password
    
    Returns:
        Success message
    """
    try:
        if password_request.new_password != password_request.confirm_password:
            raise HTTPException(
                status_code=400,
                detail="New passwords do not match"
            )
        
        if len(password_request.new_password) < 6:
            raise HTTPException(
                status_code=400,
                detail="New password must be at least 6 characters"
            )
        
        # Get current patient
        patient = await database["patients"].find_one({"_id": ObjectId(patient_id)})
        
        if not patient:
            raise HTTPException(
                status_code=404,
                detail="Patient not found"
            )
        
        # Verify old password
        if patient.get("password") != password_request.old_password:
            raise HTTPException(
                status_code=401,
                detail="Current password is incorrect"
            )
        
        # Update password
        result = await database["patients"].find_one_and_update(
            {"_id": ObjectId(patient_id)},
            {
                "$set": {
                    "password": password_request.new_password,
                    "updated_at": datetime.utcnow().isoformat()
                }
            }
        )
        
        return {
            "success": True,
            "message": "Password changed successfully"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error changing password: {str(e)}"
        )


# -----------------------
# Patient Dashboard Endpoints
# -----------------------

@router.get("/dashboard/{patient_id}", response_model=PatientDashboardResponse, tags=["Dashboard"])
async def get_patient_dashboard(patient_id: str):
    """
    Get patient dashboard information
    
    Args:
        patient_id: Patient ID
    
    Returns:
        Dashboard with key metrics
    """
    try:
        # Get patient info
        patient = await database["patients"].find_one({"_id": ObjectId(patient_id)})
        
        if not patient:
            raise HTTPException(
                status_code=404,
                detail="Patient not found"
            )
        
        # Get all sessions for patient
        sessions = await database["sessions"].find({
            "user_id": patient_id
        }).to_list(length=None)
        
        # Calculate statistics
        completed_sessions = sum(1 for s in sessions if s.get("status") == "completed")
        pending_sessions = sum(1 for s in sessions if s.get("status") == "pending")
        
        # Get next appointment
        current_time = datetime.utcnow().isoformat()
        upcoming_sessions = [s for s in sessions if s.get("session_date", "") > current_time and s.get("status") != "cancelled"]
        upcoming_sessions.sort(key=lambda x: x.get("session_date", ""))
        
        next_appointment = None
        if upcoming_sessions:
            next_session = upcoming_sessions[0]
            doctor = await database["doctors"].find_one({"_id": ObjectId(next_session.get("doctor_id"))})
            next_appointment = PatientSessionInfo(
                session_id=str(next_session.get("_id")),
                doctor_name=doctor.get("full_name", "Unknown") if doctor else "Unknown",
                doctor_id=next_session.get("doctor_id", ""),
                session_date=next_session.get("session_date", ""),
                session_status=next_session.get("status", "pending"),
                duration_minutes=next_session.get("duration_minutes", 0),
                is_upcoming=True
            )
        
        # Count emotions detected
        total_emotions = 0
        for session in sessions:
            total_emotions += len(session.get("predictions", []))
        
        # Get last session date
        past_sessions = [s for s in sessions if s.get("session_date", "") <= current_time]
        past_sessions.sort(key=lambda x: x.get("session_date", ""), reverse=True)
        last_session_date = past_sessions[0].get("session_date") if past_sessions else None
        
        return PatientDashboardResponse(
            patient_id=patient_id,
            full_name=f"{patient.get('first_name')} {patient.get('last_name')}",
            email=patient.get("email"),
            next_appointment=next_appointment,
            assigned_doctors_count=len(patient.get("assigned_doctors", [])),
            completed_sessions=completed_sessions,
            pending_sessions=pending_sessions,
            total_emotional_records=total_emotions,
            last_session_date=last_session_date,
            member_since=patient.get("created_at", "")
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching dashboard: {str(e)}"
        )


@router.get("/sessions/{patient_id}", response_model=PatientSessionsResponse, tags=["Dashboard"])
async def get_patient_sessions(patient_id: str):
    """
    Get all sessions for patient (past and upcoming)
    
    Args:
        patient_id: Patient ID
    
    Returns:
        Patient's sessions with doctor information
    """
    try:
        # Get all sessions
        sessions = await database["sessions"].find({
            "user_id": patient_id
        }).to_list(length=None)
        
        current_time = datetime.utcnow().isoformat()
        sessions_info = []
        
        for session in sessions:
            doctor = await database["doctors"].find_one({"_id": ObjectId(session.get("doctor_id"))})
            
            is_upcoming = session.get("session_date", "") > current_time
            
            # Build emotion summary
            emotion_summary = {}
            for pred in session.get("predictions", []):
                emotion = pred.get("emotion", "Unknown")
                emotion_summary[emotion] = emotion_summary.get(emotion, 0) + 1
            
            sessions_info.append(
                PatientSessionInfo(
                    session_id=str(session.get("_id")),
                    doctor_name=doctor.get("full_name", "Unknown") if doctor else "Unknown",
                    doctor_id=session.get("doctor_id", ""),
                    session_date=session.get("session_date", ""),
                    session_status=session.get("status", "pending"),
                    duration_minutes=session.get("duration_minutes", 0),
                    emotion_summary=emotion_summary if emotion_summary else None,
                    is_upcoming=is_upcoming
                )
            )
        
        # Sort: upcoming first, then past (most recent)
        sessions_info.sort(key=lambda x: (not x.is_upcoming, x.session_date if not x.is_upcoming else ""), reverse=False)
        
        # Count statistics
        completed = sum(1 for s in sessions_info if s.session_status == "completed")
        upcoming = sum(1 for s in sessions_info if s.is_upcoming)
        
        return PatientSessionsResponse(
            patient_id=patient_id,
            total_sessions=len(sessions_info),
            upcoming_sessions=upcoming,
            completed_sessions=completed,
            sessions=sessions_info
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching patient sessions: {str(e)}"
        )


@router.get("/stats/{patient_id}", response_model=PatientStatsResponse, tags=["Dashboard"])
async def get_patient_stats(patient_id: str):
    """
    Get patient account statistics
    
    Args:
        patient_id: Patient ID
    
    Returns:
        Detailed account statistics
    """
    try:
        # Get patient
        patient = await database["patients"].find_one({"_id": ObjectId(patient_id)})
        
        if not patient:
            raise HTTPException(
                status_code=404,
                detail="Patient not found"
            )
        
        # Get sessions
        sessions = await database["sessions"].find({
            "user_id": patient_id
        }).to_list(length=None)
        
        # Count by status
        completed = sum(1 for s in sessions if s.get("status") == "completed")
        pending = sum(1 for s in sessions if s.get("status") == "pending")
        cancelled = sum(1 for s in sessions if s.get("status") == "cancelled")
        
        # Count emotions
        total_emotions = 0
        for session in sessions:
            total_emotions += len(session.get("predictions", []))
        
        # Get last activity
        past_sessions = [s for s in sessions if s.get("session_date", "") <= datetime.utcnow().isoformat()]
        past_sessions.sort(key=lambda x: x.get("session_date", ""), reverse=True)
        last_activity = past_sessions[0].get("session_date") if past_sessions else None
        
        return PatientStatsResponse(
            patient_id=patient_id,
            total_sessions=len(sessions),
            completed_sessions=completed,
            pending_sessions=pending,
            cancelled_sessions=cancelled,
            assigned_doctors=len(patient.get("assigned_doctors", [])),
            total_emotions_detected=total_emotions,
            registration_date=patient.get("created_at", ""),
            last_activity_date=last_activity
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching patient stats: {str(e)}"
        )


# -----------------------
# Additional Endpoints
# -----------------------

@router.get("/search/", response_model=PatientSearchResponse, tags=["Search"])
async def search_patients(
    query: str = Query(..., min_length=1, description="Search by name or email"),
    limit: int = Query(20, ge=1, le=100, description="Maximum results")
):
    """
    Search patients by name or email
    
    Args:
        query: Search query (name or email)
        limit: Maximum results to return
    
    Returns:
        Matching patients
    """
    try:
        # Search in first_name, last_name, or email
        search_pattern = {"$regex": query, "$options": "i"}
        
        patients = await database["patients"].find({
            "$or": [
                {"first_name": search_pattern},
                {"last_name": search_pattern},
                {"email": search_pattern}
            ],
            "is_active": True
        }).limit(limit).to_list(length=limit)
        
        patient_list = [PatientResponse(**patient_helper(p)) for p in patients]
        
        return PatientSearchResponse(
            total_results=len(patient_list),
            patients=patient_list
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error searching patients: {str(e)}"
        )


@router.get("/profile/{patient_id}", response_model=PatientProfileResponse, tags=["Profile"])
async def get_patient_profile(patient_id: str):
    """
    Get complete patient profile with all information and sessions

    Args:
        patient_id: Patient ID
    
    Returns:
        Complete patient profile
    """
    try:
        # Get patient info
        patient = await database["patients"].find_one({"_id": ObjectId(patient_id)})
        
        if not patient:
            raise HTTPException(
                status_code=404,
                detail="Patient not found"
            )
        
        patient_response = PatientResponse(**patient_helper(patient))
        
        # Get sessions
        sessions = await database["sessions"].find({
            "user_id": patient_id
        }).to_list(length=None)
        
        current_time = datetime.utcnow().isoformat()
        upcoming = []
        past = []
        
        for session in sessions:
            doctor = await database["doctors"].find_one({"_id": ObjectId(session.get("doctor_id"))})
            
            is_upcoming = session.get("session_date", "") > current_time
            
            emotion_summary = {}
            for pred in session.get("predictions", []):
                emotion = pred.get("emotion", "Unknown")
                emotion_summary[emotion] = emotion_summary.get(emotion, 0) + 1
            
            session_info = PatientSessionInfo(
                session_id=str(session.get("_id")),
                doctor_name=doctor.get("full_name", "Unknown") if doctor else "Unknown",
                doctor_id=session.get("doctor_id", ""),
                session_date=session.get("session_date", ""),
                session_status=session.get("status", "pending"),
                duration_minutes=session.get("duration_minutes", 0),
                emotion_summary=emotion_summary if emotion_summary else None,
                is_upcoming=is_upcoming
            )
            
            if is_upcoming:
                upcoming.append(session_info)
            else:
                past.append(session_info)
        
        upcoming.sort(key=lambda x: x.session_date)
        past.sort(key=lambda x: x.session_date, reverse=True)
        
        # Get assigned doctors
        assigned_doctors_info = []
        for doc_id in patient.get("assigned_doctors", []):
            doctor = await database["doctors"].find_one({"_id": ObjectId(doc_id)})
            if doctor:
                assigned_doctors_info.append({
                    "doctor_id": str(doctor["_id"]),
                    "full_name": doctor.get("full_name"),
                    "specialization": doctor.get("specialization"),
                    "email": doctor.get("email")
                })
        
        # Get stats
        stats = PatientStatsResponse(
            patient_id=patient_id,
            total_sessions=len(sessions),
            completed_sessions=sum(1 for s in sessions if s.get("status") == "completed"),
            pending_sessions=sum(1 for s in sessions if s.get("status") == "pending"),
            cancelled_sessions=sum(1 for s in sessions if s.get("status") == "cancelled"),
            assigned_doctors=len(assigned_doctors_info),
            total_emotions_detected=sum(len(s.get("predictions", [])) for s in sessions),
            registration_date=patient.get("created_at", ""),
            last_activity_date=past[0].session_date if past else None
        )
        
        return PatientProfileResponse(
            patient_info=patient_response,
            upcoming_sessions=upcoming,
            past_sessions=past,
            assigned_doctors=assigned_doctors_info,
            account_stats=stats
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching patient profile: {str(e)}"
        )


@router.get("/stats/count", tags=["Statistics"])
async def get_patient_count():
    """Get total count of active patients"""
    try:
        total = await database["patients"].count_documents({"is_active": True})
        return {"total_patients": total}
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error getting patient count: {str(e)}"
        )
