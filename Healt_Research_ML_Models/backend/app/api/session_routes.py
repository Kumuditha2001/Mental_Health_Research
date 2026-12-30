"""
Session Routes

Provides RESTful endpoints for patient-doctor session management:
- Create therapeutic session
- Get session details
- Update session information
- List sessions (for doctor or patient)
- Add notes/observations to session
- Get emotion history for a session
- Get available doctors for a time range
- Get user's past and upcoming sessions

Endpoints:
- POST / - Create new session
- GET /{session_id} - Get session details
- PUT /{session_id} - Update session
- GET / - List sessions (with filters)
- POST /{session_id}/notes - Add notes to session
- GET /{session_id}/emotions - Get emotion analysis
- DELETE /{session_id} - Delete session
- GET /doctors/available - Get available doctors for date/time range
- GET /user/{user_id}/sessions - Get past and upcoming sessions for user
- GET /stats/summary - Get session statistics
"""

from fastapi import APIRouter, HTTPException, Body, Query
from pydantic import BaseModel, Field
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
class EmotionRecord(BaseModel):
    """Single emotion detection record"""
    emotion: str = Field(..., description="Detected emotion")
    confidence: float = Field(..., ge=0, le=1, description="Confidence score")
    timestamp: str = Field(..., description="When emotion was detected")
    frame_number: Optional[int] = None


class SessionNote(BaseModel):
    """Doctor's session note"""
    content: str = Field(..., description="Note content")
    note_type: str = Field(
        default="observation",
        description="Type: observation, prescription, recommendation, etc."
    )
    timestamp: Optional[str] = None


class SessionBase(BaseModel):
    """Base session information"""
    doctor_id: str = Field(..., description="MongoDB ObjectId of the doctor")
    doctor_name: str = Field(..., description="Name of the doctor")
    patient_id: str = Field(..., description="MongoDB ObjectId of the patient")
    patient_name: str = Field(..., description="Name of the patient")
    session_date: str = Field(..., description="Session date (ISO format)")
    session_time: str = Field(..., description="Session time (HH:MM)")
    # session_type: str = Field(
    #     default="consultation",
    #     description="Type: consultation, follow-up, video-call, etc."
    # )


class SessionCreate(SessionBase):
    """Session creation request"""
    notes: Optional[str] = None


class AvailableDoctorsRequest(BaseModel):
    """Request for available doctors"""
    start_datetime: str = Field(..., description="Session start datetime (ISO format)")
    end_datetime: str = Field(..., description="Session end datetime (ISO format)")


class AvailableDoctorResponse(BaseModel):
    """Available doctor response"""
    doctor_id: str
    doctor_name: str


class AvailableDoctorsListResponse(BaseModel):
    """List of available doctors"""
    total: int
    available_doctors: List[AvailableDoctorResponse]


class SessionWithDoctorInfo(BaseModel):
    """Session with doctor information"""
    session_id: str = Field(alias="id")
    session_date: str
    doctor_id: str
    doctor_name: str
    status: str

    class Config:
        populate_by_name = True


class UserSessionsResponse(BaseModel):
    """User sessions separated into past and upcoming"""
    past_sessions: List[SessionWithDoctorInfo] = []
    upcoming_sessions: List[SessionWithDoctorInfo] = []


class SessionUpdate(BaseModel):
    """Session update request"""
    duration_minutes: Optional[int] = None
    session_type: Optional[str] = None
    status: Optional[str] = None


class SessionResponse(SessionBase):
    """Session response model"""
    id: str = Field(alias="_id")
    status: str
    emotions: List[EmotionRecord] = []
    notes: List[SessionNote] = []
    created_at: str
    updated_at: str
    is_active: bool

    class Config:
        populate_by_name = True


class SessionListResponse(BaseModel):
    """List of sessions response"""
    total: int
    sessions: List[SessionResponse]


class EmotionAnalysisResponse(BaseModel):
    """Emotion analysis for a session"""
    session_id: str
    total_emotions_detected: int
    emotion_distribution: Dict[str, int]
    most_prevalent_emotion: Optional[str] = None
    emotion_records: List[EmotionRecord] = []


# -----------------------
# Router Setup
# -----------------------
router = APIRouter(prefix="", tags=["Session Management"])


# -----------------------
# Helper Functions
# -----------------------
def session_helper(session) -> dict:
    """Convert MongoDB session document to response format"""
    return {
        "_id": str(session["_id"]),
        "doctor_id": session.get("doctor_id"),
        "doctor_name": session.get("doctor_name"),
        "patient_id": session.get("patient_id"),
        "patient_name": session.get("patient_name"),
        "session_date": session.get("session_date"),
        "session_time": session.get("session_time"),
        "status": session.get("status", "pending"),
        "emotions": session.get("emotions", []),
        "notes": session.get("notes", []),
        "created_at": session.get("created_at"),
        "updated_at": session.get("updated_at"),
        "is_active": session.get("is_active", True),
    }


# -----------------------
# API Endpoints
# -----------------------

@router.post("/SessionCreate", response_model=SessionResponse, status_code=201)
async def create_session(session: SessionCreate = Body(...)):
    """
    Create a new therapeutic session
    
    Args:
        session: Session information including doctor_id, patient_id, date, etc.
    
    Returns:
        Newly created session
    """
    try:
        session_dict = session.dict()
        
        # Add timestamps and default status
        now = datetime.utcnow().isoformat()
        session_dict.update({
            "status": "pending",
            "emotions": [],
            "notes": [],
            "created_at": now,
            "updated_at": now,
            "is_active": True
        })
        
        # Validate doctor exists
        doctor = await database["doctors"].find_one({"_id": ObjectId(session_dict["doctor_id"])})
        if not doctor:
            raise HTTPException(status_code=400, detail="Doctor not found")
        
        # Validate patient exists (optional, depends on your schema)
        patient = await database["patients"].find_one({"_id": ObjectId(session_dict["patient_id"])})
        if not patient:
            raise HTTPException(status_code=400, detail="Patient not found")
        
        # Insert into database
        result = await database["sessions"].insert_one(session_dict)
        
        # Fetch and return created session
        created_session = await database["sessions"].find_one({"_id": result.inserted_id})
        
        return SessionResponse(**session_helper(created_session))
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error creating session: {str(e)}"
        )


@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(session_id: str):
    """
    Get session details by ID
    
    Args:
        session_id: MongoDB ObjectId of the session
    
    Returns:
        Session information
    """
    try:
        session = await database["sessions"].find_one({"_id": ObjectId(session_id)})
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return SessionResponse(**session_helper(session))
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid session ID or database error: {str(e)}"
        )


@router.get("/", response_model=SessionListResponse)
async def list_sessions(
    doctor_id: Optional[str] = Query(None, description="Filter by doctor ID"),
    patient_id: Optional[str] = Query(None, description="Filter by patient ID"),
    skip: int = Query(0, ge=0, description="Number of sessions to skip"),
    limit: int = Query(10, ge=1, le=100, description="Maximum number of sessions to return"),
    active_only: bool = Query(True, description="Show only active sessions"),
    status: Optional[str] = Query(None, description="Filter by status")
):
    """
    List sessions with optional filters
    
    Args:
        doctor_id: Filter by doctor
        patient_id: Filter by patient
        skip: Pagination skip
        limit: Pagination limit
        active_only: Filter by active status
        status: Filter by session status
    
    Returns:
        List of sessions
    """
    try:
        query = {"is_active": True} if active_only else {}
        
        if doctor_id:
            query["doctor_id"] = doctor_id
        if patient_id:
            query["patient_id"] = patient_id
        if status:
            query["status"] = status
        
        total = await database["sessions"].count_documents(query)
        sessions = await database["sessions"].find(query).skip(skip).limit(limit).to_list(length=limit)
        
        session_list = [SessionResponse(**session_helper(s)) for s in sessions]
        
        return SessionListResponse(total=total, sessions=session_list)
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error listing sessions: {str(e)}"
        )


@router.put("/{session_id}", response_model=SessionResponse)
async def update_session(
    session_id: str,
    session_update: SessionUpdate = Body(...)
):
    """
    Update session information
    
    Args:
        session_id: MongoDB ObjectId of the session
        session_update: Fields to update
    
    Returns:
        Updated session
    """
    try:
        update_data = session_update.dict(exclude_unset=True)
        
        if not update_data:
            raise HTTPException(status_code=400, detail="No fields to update")
        
        # Add updated timestamp
        update_data["updated_at"] = datetime.utcnow().isoformat()
        
        # Update document
        result = await database["sessions"].find_one_and_update(
            {"_id": ObjectId(session_id)},
            {"$set": update_data},
            return_document=True
        )
        
        if not result:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return SessionResponse(**session_helper(result))
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Error updating session: {str(e)}"
        )


@router.post("/{session_id}/notes", status_code=201)
async def add_session_note(
    session_id: str,
    note: SessionNote = Body(...)
):
    """
    Add a note to session
    
    Args:
        session_id: MongoDB ObjectId of the session
        note: Note content and type
    
    Returns:
        Updated session with new note
    """
    try:
        note_dict = note.dict()
        note_dict["timestamp"] = datetime.utcnow().isoformat()
        
        result = await database["sessions"].find_one_and_update(
            {"_id": ObjectId(session_id)},
            {
                "$push": {"notes": note_dict},
                "$set": {"updated_at": datetime.utcnow().isoformat()}
            },
            return_document=True
        )
        
        if not result:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return SessionResponse(**session_helper(result))
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Error adding note: {str(e)}"
        )


@router.post("/{session_id}/emotions", status_code=201)
async def add_emotion_record(
    session_id: str,
    emotion_record: EmotionRecord = Body(...)
):
    """
    Add emotion detection record to session
    
    Args:
        session_id: MongoDB ObjectId of the session
        emotion_record: Emotion detection data
    
    Returns:
        Updated session
    """
    try:
        emotion_dict = emotion_record.dict()
        if not emotion_dict.get("timestamp"):
            emotion_dict["timestamp"] = datetime.utcnow().isoformat()
        
        result = await database["sessions"].find_one_and_update(
            {"_id": ObjectId(session_id)},
            {
                "$push": {"emotions": emotion_dict},
                "$set": {"updated_at": datetime.utcnow().isoformat()}
            },
            return_document=True
        )
        
        if not result:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return SessionResponse(**session_helper(result))
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Error adding emotion record: {str(e)}"
        )


@router.get("/{session_id}/emotions", response_model=EmotionAnalysisResponse)
async def get_emotion_analysis(session_id: str):
    """
    Get emotion analysis for a session
    
    Args:
        session_id: MongoDB ObjectId of the session
    
    Returns:
        Emotion distribution and analysis
    """
    try:
        session = await database["sessions"].find_one({"_id": ObjectId(session_id)})
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        emotions = session.get("emotions", [])
        emotion_distribution = {}
        
        for emotion_rec in emotions:
            emotion_name = emotion_rec.get("emotion", "Unknown")
            emotion_distribution[emotion_name] = emotion_distribution.get(emotion_name, 0) + 1
        
        most_prevalent = max(emotion_distribution, key=emotion_distribution.get) if emotion_distribution else None
        
        return EmotionAnalysisResponse(
            session_id=session_id,
            total_emotions_detected=len(emotions),
            emotion_distribution=emotion_distribution,
            most_prevalent_emotion=most_prevalent,
            emotion_records=emotions
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Error getting emotion analysis: {str(e)}"
        )


@router.delete("/{session_id}", status_code=204)
async def delete_session(session_id: str):
    """
    Soft delete a session (mark as inactive)
    
    Args:
        session_id: MongoDB ObjectId of the session
    """
    try:
        result = await database["sessions"].find_one_and_update(
            {"_id": ObjectId(session_id)},
            {
                "$set": {
                    "is_active": False,
                    "status": "deleted",
                    "updated_at": datetime.utcnow().isoformat()
                }
            }
        )
        
        if not result:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return None
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Error deleting session: {str(e)}"
        )


@router.get("/stats/summary")
async def get_session_summary(doctor_id: Optional[str] = None):
    """
    Get session statistics
    
    Args:
        doctor_id: Optional filter by doctor
    
    Returns:
        Session statistics
    """
    try:
        query = {"is_active": True}
        if doctor_id:
            query["doctor_id"] = doctor_id
        
        total_sessions = await database["sessions"].count_documents(query)
        
        return {
            "total_sessions": total_sessions,
            "filter": query
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error getting summary: {str(e)}"
        )


@router.get("/doctors/available", response_model=AvailableDoctorsListResponse)
async def get_available_doctors(
    start_datetime: str = Query(..., description="Session start datetime (ISO format)"),
    end_datetime: str = Query(..., description="Session end datetime (ISO format)")
):
    """
    Get list of available doctors for a given time range
    (Doctors who don't have sessions booked during this period)
    
    Args:
        start_datetime: Session start datetime
        end_datetime: Session end datetime
    
    Returns:
        List of available doctors with their IDs and names
    """
    try:
        # Find all sessions that overlap with the requested time range
        booked_sessions = await database["sessions"].find({
            "session_date": {
                "$gte": start_datetime,
                "$lt": end_datetime
            },
            "is_active": True,
            "status": {"$ne": "deleted"}
        }).to_list(length=None)
        
        # Get doctor IDs who are booked
        booked_doctor_ids = set()
        for session in booked_sessions:
            if "doctor_id" in session:
                booked_doctor_ids.add(session["doctor_id"])
        
        # Get all doctors
        all_doctors = await database["doctors"].find({}).to_list(length=None)


        
        # Filter available doctors (those not booked)
        available_doctors = [
            AvailableDoctorResponse(
                doctor_id=str(doc["_id"]),
                doctor_name=doc.get("full_name", "Unknown")
            )
            for doc in all_doctors
            if str(doc["_id"]) not in booked_doctor_ids
        ]
        
        return AvailableDoctorsListResponse(
            total=len(available_doctors),
            available_doctors=available_doctors
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching available doctors: {str(e)}"
        )


@router.get("/user/{user_id}/sessions", response_model=UserSessionsResponse)
async def get_user_sessions(user_id: str):
    """
    Get all sessions for a user (patient), separated into past and upcoming
    
    Args:
        user_id: MongoDB ObjectId of the patient/user
    
    Returns:
        UserSessionsResponse with past and upcoming sessions
    """
    try:
        # Get current datetime
        current_time = datetime.utcnow().isoformat()
        
        # Find all active sessions for this user
        sessions = await database["sessions"].find({
            "patient_id": user_id,
            "is_active": True,
            "status": {"$ne": "deleted"}
        }).to_list(length=None)
        
        past_sessions = []
        upcoming_sessions = []
        
        for session in sessions:
            # Get doctor information
            doctor = await database["doctors"].find_one(
                {"_id": ObjectId(session.get("doctor_id"))}
            )
            
            doctor_name = doctor.get("name", "Unknown") if doctor else "Unknown"
            
            session_info = SessionWithDoctorInfo(
                id=str(session["_id"]),
                session_date=session.get("session_date"),
                doctor_id=session.get("doctor_id"),
                doctor_name=doctor_name,
                status=session.get("status", "active")
            )
            
            # Separate into past and upcoming
            if session.get("session_date", "") < current_time:
                past_sessions.append(session_info)
            else:
                upcoming_sessions.append(session_info)
        
        # Sort by date
        past_sessions.sort(key=lambda x: x.session_date, reverse=True)
        upcoming_sessions.sort(key=lambda x: x.session_date)
        
        return UserSessionsResponse(
            past_sessions=past_sessions,
            upcoming_sessions=upcoming_sessions
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching user sessions: {str(e)}"
        )
