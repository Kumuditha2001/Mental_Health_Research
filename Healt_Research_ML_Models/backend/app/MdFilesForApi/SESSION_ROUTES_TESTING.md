# 📅 Session Management API Testing Guide

## 📌 Base URL
```
http://localhost:8000/api/sessions
```

## ✅ Server Setup
```bash
# Navigate to backend directory
cd d:\PROJECTS\HealthResearch\Healt_Research_ML_Models\backend

# Activate virtual environment
.venv\Scripts\activate

# Start server
python start_api.py
# OR
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

## 📋 Sample Data for Testing

### Sample Doctor IDs (ObjectId format)
```
507f1f77bcf86cd799439010
507f1f77bcf86cd799439011
507f1f77bcf86cd799439012
```

### Sample Patient IDs (ObjectId format)
```
607f1f77bcf86cd799439010
607f1f77bcf86cd799439011
607f1f77bcf86cd799439012
```

---

## 📝 1. SESSION MANAGEMENT

### 1.1 Create New Session
**Endpoint:** `POST /api/sessions/`

**Purpose:** Create a new therapeutic session between doctor and patient

**Request:**
```bash
curl -X POST "http://localhost:8000/api/sessions/" \
  -H "Content-Type: application/json" \
  -d '{
    "doctor_id": "507f1f77bcf86cd799439010",
    "doctor_name": "Dr. Sarah Johnson",
    "patient_id": "607f1f77bcf86cd799439010",
    "patient_name": "John Doe",
    "session_date": "2026-03-05T14:00:00Z",
    "duration_minutes": 60,
    "session_type": "consultation",
    "notes": "Initial mental health assessment"
  }'
```

**Parameters:**
- `doctor_id` (string, required) - MongoDB ObjectId of the doctor
- `doctor_name` (string, required) - Name of the doctor
- `patient_id` (string, required) - MongoDB ObjectId of the patient
- `patient_name` (string, required) - Name of the patient
- `session_date` (string, required) - ISO format datetime
- `duration_minutes` (integer, required) - Session duration in minutes (≥1)
- `session_type` (string, optional) - Type of session (default: "consultation")
- `notes` (string, optional) - Additional notes

**Response (Success - 201):**
```json
{
  "id": "507f191e810c19729de860ea",
  "doctor_id": "507f1f77bcf86cd799439010",
  "doctor_name": "Dr. Sarah Johnson",
  "patient_id": "607f1f77bcf86cd799439010",
  "patient_name": "John Doe",
  "session_date": "2026-03-05T14:00:00Z",
  "duration_minutes": 60,
  "session_type": "consultation",
  "status": "active",
  "emotions": [],
  "notes": [],
  "created_at": "2026-03-01T10:30:00.000000Z",
  "updated_at": "2026-03-01T10:30:00.000000Z",
  "is_active": true
}
```

**Response (Error - Doctor Not Found):**
```json
{
  "detail": "Doctor not found"
}
```

---

### 1.2 Get Session Details
**Endpoint:** `GET /api/sessions/{session_id}`

**Purpose:** Retrieve specific session information

**Request:**
```bash
curl -X GET "http://localhost:8000/api/sessions/507f191e810c19729de860ea"
```

**Response (Success - 200):**
```json
{
  "id": "507f191e810c19729de860ea",
  "doctor_id": "507f1f77bcf86cd799439010",
  "doctor_name": "Dr. Sarah Johnson",
  "patient_id": "607f1f77bcf86cd799439010",
  "patient_name": "John Doe",
  "session_date": "2026-03-05T14:00:00Z",
  "duration_minutes": 60,
  "session_type": "consultation",
  "status": "active",
  "emotions": [
    {
      "emotion": "Happy",
      "confidence": 0.92,
      "timestamp": "2026-03-05T14:05:00Z",
      "frame_number": 150
    }
  ],
  "notes": [
    {
      "content": "Patient shows positive progress",
      "note_type": "observation",
      "timestamp": "2026-03-05T15:00:00Z"
    }
  ],
  "created_at": "2026-03-01T10:30:00Z",
  "updated_at": "2026-03-05T15:00:00Z",
  "is_active": true
}
```

**Response (Error - Not Found):**
```json
{
  "detail": "Session not found"
}
```

---

### 1.3 List Sessions with Filters
**Endpoint:** `GET /api/sessions/`

**Purpose:** List sessions with optional filters and pagination

**Request:**
```bash
curl -X GET "http://localhost:8000/api/sessions/" \
  -H "Content-Type: application/json" \
  -G \
  -d "doctor_id=507f1f77bcf86cd799439010" \
  -d "skip=0" \
  -d "limit=10" \
  -d "active_only=true" \
  -d "status=active"
```

**Query Parameters:**
- `doctor_id` (string, optional) - Filter by doctor ID
- `patient_id` (string, optional) - Filter by patient ID
- `status` (string, optional) - Filter by session status
- `skip` (integer, optional, default=0) - Pagination skip
- `limit` (integer, optional, default=10, max=100) - Maximum results
- `active_only` (boolean, optional, default=true) - Show only active sessions

**Response (Success - 200):**
```json
{
  "total": 2,
  "sessions": [
    {
      "id": "507f191e810c19729de860ea",
      "doctor_id": "507f1f77bcf86cd799439010",
      "doctor_name": "Dr. Sarah Johnson",
      "patient_id": "607f1f77bcf86cd799439010",
      "patient_name": "John Doe",
      "session_date": "2026-03-05T14:00:00Z",
      "duration_minutes": 60,
      "session_type": "consultation",
      "status": "active",
      "emotions": [],
      "notes": [],
      "created_at": "2026-03-01T10:30:00Z",
      "updated_at": "2026-03-01T10:30:00Z",
      "is_active": true
    },
    {
      "id": "507f191e810c19729de860eb",
      "doctor_id": "507f1f77bcf86cd799439010",
      "doctor_name": "Dr. Sarah Johnson",
      "patient_id": "607f1f77bcf86cd799439011",
      "patient_name": "Jane Smith",
      "session_date": "2026-03-06T15:00:00Z",
      "duration_minutes": 45,
      "session_type": "follow-up",
      "status": "active",
      "emotions": [],
      "notes": [],
      "created_at": "2026-03-02T11:15:00Z",
      "updated_at": "2026-03-02T11:15:00Z",
      "is_active": true
    }
  ]
}
```

---

### 1.4 Update Session
**Endpoint:** `PUT /api/sessions/{session_id}`

**Purpose:** Update session information

**Request:**
```bash
curl -X PUT "http://localhost:8000/api/sessions/507f191e810c19729de860ea" \
  -H "Content-Type: application/json" \
  -d '{
    "duration_minutes": 90,
    "session_type": "follow-up",
    "status": "completed"
  }'
```

**Parameters:**
- `duration_minutes` (integer, optional) - New session duration
- `session_type` (string, optional) - New session type
- `status` (string, optional) - New session status

**Response (Success - 200):**
```json
{
  "id": "507f191e810c19729de860ea",
  "doctor_id": "507f1f77bcf86cd799439010",
  "doctor_name": "Dr. Sarah Johnson",
  "patient_id": "607f1f77bcf86cd799439010",
  "patient_name": "John Doe",
  "session_date": "2026-03-05T14:00:00Z",
  "duration_minutes": 90,
  "session_type": "follow-up",
  "status": "completed",
  "emotions": [],
  "notes": [],
  "created_at": "2026-03-01T10:30:00Z",
  "updated_at": "2026-03-08T15:45:00Z",
  "is_active": true
}
```

---

### 1.5 Delete Session (Soft Delete)
**Endpoint:** `DELETE /api/sessions/{session_id}`

**Purpose:** Mark session as inactive (soft delete)

**Request:**
```bash
curl -X DELETE "http://localhost:8000/api/sessions/507f191e810c19729de860ea"
```

**Response (Success - 204):**
```
No content
```

---

## 📝 2. SESSION NOTES

### 2.1 Add Note to Session
**Endpoint:** `POST /api/sessions/{session_id}/notes`

**Purpose:** Add doctor's notes/observations to a session

**Request:**
```bash
curl -X POST "http://localhost:8000/api/sessions/507f191e810c19729de860ea/notes" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Patient demonstrated improved emotional regulation. Recommended daily meditation practice.",
    "note_type": "recommendation"
  }'
```

**Parameters:**
- `content` (string, required) - Note content
- `note_type` (string, optional) - Note type: observation, prescription, recommendation, etc (default: "observation")
- `timestamp` (string, optional) - Auto-generated if not provided

**Response (Success - 201):**
```json
{
  "id": "507f191e810c19729de860ea",
  "doctor_id": "507f1f77bcf86cd799439010",
  "doctor_name": "Dr. Sarah Johnson",
  "patient_id": "607f1f77bcf86cd799439010",
  "patient_name": "John Doe",
  "session_date": "2026-03-05T14:00:00Z",
  "duration_minutes": 60,
  "session_type": "consultation",
  "status": "active",
  "emotions": [],
  "notes": [
    {
      "content": "Patient demonstrated improved emotional regulation. Recommended daily meditation practice.",
      "note_type": "recommendation",
      "timestamp": "2026-03-08T15:47:23.456789Z"
    }
  ],
  "created_at": "2026-03-01T10:30:00Z",
  "updated_at": "2026-03-08T15:47:23.456789Z",
  "is_active": true
}
```

---

## 😊 3. EMOTION TRACKING

### 3.1 Add Emotion Record to Session
**Endpoint:** `POST /api/sessions/{session_id}/emotions`

**Purpose:** Record detected emotion during session

**Request:**
```bash
curl -X POST "http://localhost:8000/api/sessions/507f191e810c19729de860ea/emotions" \
  -H "Content-Type: application/json" \
  -d '{
    "emotion": "Happy",
    "confidence": 0.92,
    "timestamp": "2026-03-05T14:05:00Z",
    "frame_number": 150
  }'
```

**Parameters:**
- `emotion` (string, required) - Detected emotion
- `confidence` (float, required) - Confidence score 0.0-1.0
- `timestamp` (string, optional) - When emotion was detected
- `frame_number` (integer, optional) - Frame number if from video

**Response (Success - 201):**
```json
{
  "id": "507f191e810c19729de860ea",
  "doctor_id": "507f1f77bcf86cd799439010",
  "doctor_name": "Dr. Sarah Johnson",
  "patient_id": "607f1f77bcf86cd799439010",
  "patient_name": "John Doe",
  "session_date": "2026-03-05T14:00:00Z",
  "duration_minutes": 60,
  "session_type": "consultation",
  "status": "active",
  "emotions": [
    {
      "emotion": "Happy",
      "confidence": 0.92,
      "timestamp": "2026-03-05T14:05:00Z",
      "frame_number": 150
    }
  ],
  "notes": [],
  "created_at": "2026-03-01T10:30:00Z",
  "updated_at": "2026-03-08T15:50:00Z",
  "is_active": true
}
```

---

### 3.2 Get Emotion Analysis for Session
**Endpoint:** `GET /api/sessions/{session_id}/emotions`

**Purpose:** Get emotion distribution and analysis for a session

**Request:**
```bash
curl -X GET "http://localhost:8000/api/sessions/507f191e810c19729de860ea/emotions"
```

**Response (Success - 200):**
```json
{
  "session_id": "507f191e810c19729de860ea",
  "total_emotions_detected": 35,
  "emotion_distribution": {
    "Happy": 12,
    "Excited": 8,
    "Thoughtful": 10,
    "Sad": 3,
    "Confused": 2
  },
  "most_prevalent_emotion": "Happy",
  "emotion_records": [
    {
      "emotion": "Happy",
      "confidence": 0.92,
      "timestamp": "2026-03-05T14:05:00Z",
      "frame_number": 150
    },
    {
      "emotion": "Excited",
      "confidence": 0.87,
      "timestamp": "2026-03-05T14:05:33Z",
      "frame_number": 151
    }
  ]
}
```

---

## 👨‍⚕️ 4. DOCTOR AVAILABILITY

### 4.1 Get Available Doctors
**Endpoint:** `GET /api/sessions/doctors/available`

**Purpose:** Get list of doctors available for a specific time range

**Request:**
```bash
curl -X GET "http://localhost:8000/api/sessions/doctors/available" \
  -H "Content-Type: application/json" \
  -G \
  -d "start_datetime=2026-03-10T10:00:00Z" \
  -d "end_datetime=2026-03-10T11:00:00Z"
```

**Query Parameters:**
- `start_datetime` (string, required) - Session start time (ISO format)
- `end_datetime` (string, required) - Session end time (ISO format)

**Response (Success - 200):**
```json
{
  "total": 3,
  "available_doctors": [
    {
      "doctor_id": "507f1f77bcf86cd799439010",
      "doctor_name": "Dr. Sarah Johnson"
    },
    {
      "doctor_id": "507f1f77bcf86cd799439011",
      "doctor_name": "Dr. Michael Chen"
    },
    {
      "doctor_id": "507f1f77bcf86cd799439012",
      "doctor_name": "Dr. Emily Williams"
    }
  ]
}
```

---

## 👤 5. USER SESSION MANAGEMENT

### 5.1 Get User's Past and Upcoming Sessions
**Endpoint:** `GET /api/sessions/user/{user_id}/sessions`

**Purpose:** Get all sessions for a user separated into past and upcoming

**Request:**
```bash
curl -X GET "http://localhost:8000/api/sessions/user/607f1f77bcf86cd799439010/sessions"
```

**Response (Success - 200):**
```json
{
  "past_sessions": [
    {
      "session_id": "507f191e810c19729de860e9",
      "session_date": "2026-02-25T14:00:00Z",
      "doctor_id": "507f1f77bcf86cd799439010",
      "doctor_name": "Dr. Sarah Johnson",
      "status": "completed"
    },
    {
      "session_id": "507f191e810c19729de860e8",
      "session_date": "2026-02-18T10:30:00Z",
      "doctor_id": "507f1f77bcf86cd799439011",
      "doctor_name": "Dr. Michael Chen",
      "status": "completed"
    }
  ],
  "upcoming_sessions": [
    {
      "session_id": "507f191e810c19729de860ea",
      "session_date": "2026-03-05T14:00:00Z",
      "doctor_id": "507f1f77bcf86cd799439010",
      "doctor_name": "Dr. Sarah Johnson",
      "status": "active"
    },
    {
      "session_id": "507f191e810c19729de860eb",
      "session_date": "2026-03-12T15:00:00Z",
      "doctor_id": "507f1f77bcf86cd799439012",
      "doctor_name": "Dr. Emily Williams",
      "status": "active"
    }
  ]
}
```

---

## 📊 6. SESSION STATISTICS

### 6.1 Get Session Summary/Statistics
**Endpoint:** `GET /api/sessions/stats/summary`

**Purpose:** Get overall session statistics

**Request:**
```bash
curl -X GET "http://localhost:8000/api/sessions/stats/summary"
```

**Optional Query Parameters:**
- `doctor_id` (string, optional) - Filter statistics by specific doctor

**Response (Success - 200):**
```json
{
  "total_sessions": 25,
  "filter": {
    "is_active": true
  }
}
```

---

## 🐛 ERROR HANDLING

### Common Error Responses

**400 - Invalid Session ID:**
```json
{
  "detail": "Invalid session ID or database error: [error details]"
}
```

**400 - No Fields to Update:**
```json
{
  "detail": "No fields to update"
}
```

**404 - Session Not Found:**
```json
{
  "detail": "Session not found"
}
```

**404 - Doctor Not Found:**
```json
{
  "detail": "Doctor not found"
}
```

**404 - Patient Not Found:**
```json
{
  "detail": "Patient not found"
}
```

**500 - Server Error:**
```json
{
  "detail": "Error [operation]: [error details]"
}
```

---

## 📝 TESTING CHECKLIST

- [ ] Create new session successfully
- [ ] Get session details by ID works
- [ ] List sessions with filters works
- [ ] Pagination works correctly
- [ ] Update session fields works
- [ ] Delete session (soft delete) works
- [ ] Add notes to session works
- [ ] Add emotion records works
- [ ] Get emotion analysis works
- [ ] Get available doctors works
- [ ] Get user's sessions works (past and upcoming)
- [ ] Get session statistics works
- [ ] Error handling for invalid IDs
- [ ] Error handling for missing required fields

---

## 🔗 Related Documentation
- [TESTING_APIS_COMPLETE.md](./TESTING_APIS_COMPLETE.md) - Patient API Testing
- [EMOTION_API_TESTING.md](./EMOTION_API_TESTING.md) - Emotion Detection API
- [API Documentation](./docs) - Full API Documentation
