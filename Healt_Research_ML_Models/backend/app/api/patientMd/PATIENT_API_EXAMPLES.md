"""
Patient API - Quick Usage Examples

These examples demonstrate common workflows for patient management.
"""

# =============================
# 1. PATIENT REGISTRATION & LOGIN
# =============================

# Register a new patient
POST /api/patients/register
{
  "first_name": "John",
  "last_name": "Doe",
  "email": "john.doe@example.com",
  "password": "password123",
  "confirm_password": "password123",
  "phone": "+1234567890",
  "date_of_birth": "1990-01-01",
  "gender": "Male",
  "address": "123 Main St",
  "emergency_contact": "+1987654321",
  "medical_history": "None"
}

Response: {
  "success": true,
  "message": "Patient registered successfully",
  "patient_id": "507f1f77bcf86cd799439011",
  "email": "john.doe@example.com"
}

# Store this patient_id for future requests!


# Login with credentials
POST /api/patients/login
{
  "email": "john.doe@example.com",
  "password": "password123"
}

Response: {
  "success": true,
  "message": "Login successful",
  "patient_id": "507f1f77bcf86cd799439011",
  "first_name": "John",
  "email": "john.doe@example.com",
  "has_assigned_doctors": false
}


# =============================
# 2. VIEW PATIENT PROFILE
# =============================

# Get complete patient profile with everything
GET /api/patients/profile/507f1f77bcf86cd799439011

Response: {
  "patient_info": {
    "id": "507f1f77bcf86cd799439011",
    "first_name": "John",
    "last_name": "Doe",
    "email": "john.doe@example.com",
    "phone": "+1234567890",
    "date_of_birth": "1990-01-01",
    "created_at": "2024-03-01T10:00:00.000Z",
    "is_active": true,
    "assigned_doctors": ["507f1f77bcf86cd799439012"]
  },
  "upcoming_sessions": [
    {
      "session_id": "507f1f77bcf86cd799439020",
      "doctor_name": "Dr. Smith",
      "session_date": "2024-03-05T14:00:00.000Z",
      "session_status": "pending",
      "duration_minutes": 60,
      "is_upcoming": true
    }
  ],
  "past_sessions": [
    {
      "session_id": "507f1f77bcf86cd799439019",
      "doctor_name": "Dr. Johnson",
      "session_date": "2024-02-28T15:30:00.000Z",
      "session_status": "completed",
      "duration_minutes": 45,
      "emotion_summary": {"Happy": 25, "Neutral": 15},
      "is_upcoming": false
    }
  ],
  "assigned_doctors": [
    {
      "doctor_id": "507f1f77bcf86cd799439012",
      "full_name": "Dr. Smith",
      "specialization": "Psychology",
      "email": "dr.smith@hospital.com"
    }
  ],
  "account_stats": {
    "total_sessions": 5,
    "completed_sessions": 4,
    "pending_sessions": 1,
    "assigned_doctors": 1,
    "total_emotions_detected": 120,
    "registration_date": "2024-03-01T10:00:00.000Z"
  }
}


# =============================
# 3. UPDATE PATIENT INFORMATION
# =============================

# Update patient profile
PUT /api/patients/update/507f1f77bcf86cd799439011
{
  "phone": "+9876543210",
  "address": "456 Oak Ave",
  "medical_history": "Migraine history"
}

Response: {
  "id": "507f1f77bcf86cd799439011",
  "first_name": "John",
  "last_name": "Doe",
  "email": "john.doe@example.com",
  "phone": "+9876543210",
  "address": "456 Oak Ave",
  "medical_history": "Migraine history",
  "created_at": "2024-03-01T10:00:00.000Z",
  "updated_at": "2024-03-01T11:30:00.000Z",
  "is_active": true
}


# =============================
# 4. CHANGE PASSWORD
# =============================

POST /api/patients/change-password/507f1f77bcf86cd799439011
{
  "old_password": "password123",
  "new_password": "newpassword456",
  "confirm_password": "newpassword456"
}

Response: {
  "success": true,
  "message": "Password changed successfully"
}


# =============================
# 5. VIEW PATIENT DASHBOARD
# =============================

# Quick dashboard overview
GET /api/patients/dashboard/507f1f77bcf86cd799439011

Response: {
  "patient_id": "507f1f77bcf86cd799439011",
  "full_name": "John Doe",
  "email": "john.doe@example.com",
  "next_appointment": {
    "session_id": "507f1f77bcf86cd799439020",
    "doctor_name": "Dr. Smith",
    "session_date": "2024-03-05T14:00:00.000Z",
    "session_status": "pending",
    "duration_minutes": 60,
    "is_upcoming": true
  },
  "assigned_doctors_count": 1,
  "completed_sessions": 4,
  "pending_sessions": 1,
  "total_emotional_records": 120,
  "last_session_date": "2024-02-28T15:30:00.000Z",
  "member_since": "2024-03-01T10:00:00.000Z"
}


# =============================
# 6. VIEW ALL SESSIONS
# =============================

GET /api/patients/sessions/507f1f77bcf86cd799439011

Response: {
  "patient_id": "507f1f77bcf86cd799439011",
  "total_sessions": 5,
  "upcoming_sessions": 1,
  "completed_sessions": 4,
  "sessions": [
    {
      "session_id": "507f1f77bcf86cd799439020",
      "doctor_name": "Dr. Smith",
      "session_date": "2024-03-05T14:00:00.000Z",
      "session_status": "pending",
      "duration_minutes": 60,
      "is_upcoming": true
    },
    {
      "session_id": "507f1f77bcf86cd799439019",
      "doctor_name": "Dr. Johnson",
      "session_date": "2024-02-28T15:30:00.000Z",
      "session_status": "completed",
      "duration_minutes": 45,
      "emotion_summary": {"Happy": 25, "Neutral": 15, "Sad": 5},
      "is_upcoming": false
    }
  ]
}


# =============================
# 7. VIEW PATIENT STATISTICS
# =============================

GET /api/patients/stats/507f1f77bcf86cd799439011

Response: {
  "patient_id": "507f1f77bcf86cd799439011",
  "total_sessions": 5,
  "completed_sessions": 4,
  "pending_sessions": 1,
  "cancelled_sessions": 0,
  "assigned_doctors": 1,
  "total_emotions_detected": 120,
  "registration_date": "2024-03-01T10:00:00.000Z",
  "last_activity_date": "2024-02-28T15:30:00.000Z"
}


# =============================
# 8. SEARCH PATIENTS
# =============================

GET /api/patients/search/?query=john&limit=10

Response: {
  "total_results": 3,
  "patients": [
    {
      "id": "507f1f77bcf86cd799439011",
      "first_name": "John",
      "last_name": "Doe",
      "email": "john.doe@example.com",
      "created_at": "2024-03-01T10:00:00.000Z",
      "is_active": true
    },
    {
      "id": "507f1f77bcf86cd799439012",
      "first_name": "Jonathan",
      "last_name": "Smith",
      "email": "jonathan.smith@example.com",
      "created_at": "2024-02-28T09:00:00.000Z",
      "is_active": true
    }
  ]
}


# =============================
# 9. LIST ALL PATIENTS
# =============================

GET /api/patients/?skip=0&limit=10&active_only=true

Response: {
  "total": 42,
  "patients": [
    {
      "id": "507f1f77bcf86cd799439011",
      "first_name": "John",
      "last_name": "Doe",
      "email": "john.doe@example.com",
      "phone": "+1234567890",
      "created_at": "2024-03-01T10:00:00.000Z",
      "is_active": true
    }
  ]
}


# =============================
# 10. GET SINGLE PATIENT DETAILS
# =============================

GET /api/patients/507f1f77bcf86cd799439011

Response: {
  "id": "507f1f77bcf86cd799439011",
  "first_name": "John",
  "last_name": "Doe",
  "email": "john.doe@example.com",
  "phone": "+1234567890",
  "date_of_birth": "1990-01-01",
  "gender": "Male",
  "address": "123 Main St",
  "emergency_contact": "+1987654321",
  "medical_history": "None",
  "created_at": "2024-03-01T10:00:00.000Z",
  "updated_at": "2024-03-01T10:00:00.000Z",
  "is_active": true,
  "assigned_doctors": ["507f1f77bcf86cd799439012"]
}


# =============================
# 11. DELETE PATIENT (SOFT DELETE)
# =============================

DELETE /api/patients/softDelete/507f1f77bcf86cd799439011

Response: 204 No Content
(Patient marked as inactive but data is preserved)


# =============================
# 12. GET TOTAL PATIENT COUNT
# =============================

GET /api/patients/stats/count

Response: {
  "total_patients": 42
}


# =============================
# TYPICAL FRONTEND FLOW
# =============================

# Step 1: Register a new patient (account creation page)
POST /api/patients/register

# Step 2: Login patient (login page)
POST /api/patients/login

# Step 3: Store patient_id from login response

# Step 4: Display dashboard (dashboard page)
GET /api/patients/dashboard/{patient_id}

# Step 5: Show all sessions (sessions page)
GET /api/patients/sessions/{patient_id}

# Step 6: Show profile with edit capability (profile page)
GET /api/patients/profile/{patient_id}

# Step 7: Update profile (edit profile page)
PUT /api/patients/update/{patient_id}

# Step 8: Change password (settings page)
POST /api/patients/change-password/{patient_id}

# Step 9: Delete account (account settings)
DELETE /api/patients/softDelete/{patient_id}


# =============================
# ERROR HANDLING EXAMPLES
# =============================

# Registration with duplicate email
POST /api/patients/register
Response 400: {
  "error": "Patient with this email already exists",
  "status_code": 400
}

# Login with wrong password
POST /api/patients/login
Response 401: {
  "error": "Invalid email or password",
  "status_code": 401
}

# Update with non-existent patient
PUT /api/patients/update/invalid_id
Response 400: {
  "error": "Invalid patient ID or database error",
  "status_code": 400
}

# Access non-existent patient
GET /api/patients/507f1f77bcf86cd799439999
Response 404: {
  "error": "Patient not found",
  "status_code": 404
}
