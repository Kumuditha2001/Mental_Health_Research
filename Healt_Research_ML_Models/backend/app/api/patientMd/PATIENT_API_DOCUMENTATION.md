# Patient Routes API Documentation

## Overview
Complete patient/user management API with authentication, profile management, session tracking, and dashboard analytics.

## Base URL
All patient endpoints are prefixed with `/api/patients`

---

## Authentication Endpoints

### 1. Register Patient
**Endpoint:** `POST /api/patients/register`

**Request Body:**
```json
{
  "first_name": "John",
  "last_name": "Doe",
  "email": "john.doe@example.com",
  "password": "securepassword123",
  "confirm_password": "securepassword123",
  "phone": "+1234567890",
  "date_of_birth": "1990-01-01",
  "gender": "Male",
  "address": "123 Main Street, City, Country",
  "emergency_contact": "+1987654321",
  "medical_history": "No significant medical history"
}
```

**Response (201 Created):**
```json
{
  "success": true,
  "message": "Patient registered successfully",
  "patient_id": "507f1f77bcf86cd799439011",
  "email": "john.doe@example.com"
}
```

**Validation Rules:**
- `first_name` & `last_name`: minimum 2 characters
- `email`: valid email format
- `password`: minimum 6 characters
- `password` must match `confirm_password`
- Email must be unique (not already registered)

---

### 2. Login Patient
**Endpoint:** `POST /api/patients/login`

**Request Body:**
```json
{
  "email": "john.doe@example.com",
  "password": "securepassword123"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Login successful",
  "patient_id": "507f1f77bcf86cd799439011",
  "first_name": "John",
  "email": "john.doe@example.com",
  "has_assigned_doctors": true
}
```

**Error Responses:**
- `401 Unauthorized`: Invalid email or password
- `403 Forbidden`: Patient account is inactive

---

## Patient Management Endpoints

### 3. Get Patient Details
**Endpoint:** `GET /api/patients/{patient_id}`

**Response (200 OK):**
```json
{
  "id": "507f1f77bcf86cd799439011",
  "first_name": "John",
  "last_name": "Doe",
  "email": "john.doe@example.com",
  "phone": "+1234567890",
  "date_of_birth": "1990-01-01",
  "gender": "Male",
  "address": "123 Main Street, City, Country",
  "emergency_contact": "+1987654321",
  "medical_history": "No significant medical history",
  "created_at": "2024-01-15T10:30:00.000Z",
  "updated_at": "2024-01-15T10:30:00.000Z",
  "is_active": true,
  "assigned_doctors": ["507f1f77bcf86cd799439012"]
}
```

---

### 4. Update Patient Profile
**Endpoint:** `PUT /api/patients/update/{patient_id}`

**Request Body (all fields optional):**
```json
{
  "first_name": "Jonathan",
  "phone": "+9876543210",
  "address": "456 Oak Avenue, City, Country",
  "medical_history": "Migraine history"
}
```

**Response (200 OK):**
```json
{
  "id": "507f1f77bcf86cd799439011",
  "first_name": "Jonathan",
  "last_name": "Doe",
  "email": "john.doe@example.com",
  "phone": "+9876543210",
  "date_of_birth": "1990-01-01",
  "gender": "Male",
  "address": "456 Oak Avenue, City, Country",
  "emergency_contact": "+1987654321",
  "medical_history": "Migraine history",
  "created_at": "2024-01-15T10:30:00.000Z",
  "updated_at": "2024-01-15T11:45:00.000Z",
  "is_active": true,
  "assigned_doctors": ["507f1f77bcf86cd799439012"]
}
```

**Validation:**
- If email is updated, it must be unique
- Only provided fields are updated

---

### 5. Delete Patient (Soft Delete)
**Endpoint:** `DELETE /api/patients/softDelete/{patient_id}`

**Response (204 No Content)**

**Note:** Soft delete marks the account as inactive without permanently deleting data

---

### 6. Change Password
**Endpoint:** `POST /api/patients/change-password/{patient_id}`

**Request Body:**
```json
{
  "old_password": "securepassword123",
  "new_password": "newpassword456",
  "confirm_password": "newpassword456"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Password changed successfully"
}
```

**Validation:**
- Old password must be correct
- New password must be at least 6 characters
- New passwords must match

---

### 7. List All Patients
**Endpoint:** `GET /api/patients/`

**Query Parameters:**
- `skip` (default: 0): Number of records to skip
- `limit` (default: 10, max: 100): Maximum records to return
- `active_only` (default: true): Show only active patients

**Response (200 OK):**
```json
{
  "total": 25,
  "patients": [
    {
      "id": "507f1f77bcf86cd799439011",
      "first_name": "John",
      "last_name": "Doe",
      "email": "john.doe@example.com",
      "phone": "+1234567890",
      "date_of_birth": "1990-01-01",
      "gender": "Male",
      "address": "123 Main Street, City, Country",
      "emergency_contact": "+1987654321",
      "medical_history": "No significant medical history",
      "created_at": "2024-01-15T10:30:00.000Z",
      "updated_at": "2024-01-15T10:30:00.000Z",
      "is_active": true,
      "assigned_doctors": ["507f1f77bcf86cd799439012"]
    }
  ]
}
```

---

## Patient Dashboard Endpoints

### 8. Get Patient Dashboard
**Endpoint:** `GET /api/patients/dashboard/{patient_id}`

**Response (200 OK):**
```json
{
  "patient_id": "507f1f77bcf86cd799439011",
  "full_name": "John Doe",
  "email": "john.doe@example.com",
  "next_appointment": {
    "session_id": "507f1f77bcf86cd799439020",
    "doctor_name": "Dr. Smith",
    "doctor_id": "507f1f77bcf86cd799439012",
    "session_date": "2024-03-05T14:00:00.000Z",
    "session_status": "pending",
    "duration_minutes": 60,
    "emotion_summary": null,
    "is_upcoming": true
  },
  "assigned_doctors_count": 2,
  "completed_sessions": 5,
  "pending_sessions": 1,
  "total_emotional_records": 120,
  "last_session_date": "2024-02-28T15:30:00.000Z",
  "member_since": "2024-01-15T10:30:00.000Z"
}
```

---

### 9. Get Patient Sessions
**Endpoint:** `GET /api/patients/sessions/{patient_id}`

**Response (200 OK):**
```json
{
  "patient_id": "507f1f77bcf86cd799439011",
  "total_sessions": 6,
  "upcoming_sessions": 1,
  "completed_sessions": 5,
  "sessions": [
    {
      "session_id": "507f1f77bcf86cd799439020",
      "doctor_name": "Dr. Smith",
      "doctor_id": "507f1f77bcf86cd799439012",
      "session_date": "2024-03-05T14:00:00.000Z",
      "session_status": "pending",
      "duration_minutes": 60,
      "emotion_summary": null,
      "is_upcoming": true
    },
    {
      "session_id": "507f1f77bcf86cd799439019",
      "doctor_name": "Dr. Johnson",
      "doctor_id": "507f1f77bcf86cd799439013",
      "session_date": "2024-02-28T15:30:00.000Z",
      "session_status": "completed",
      "duration_minutes": 45,
      "emotion_summary": {
        "Happy": 25,
        "Neutral": 15,
        "Sad": 5
      },
      "is_upcoming": false
    }
  ]
}
```

**Session sorted by:**
- Upcoming sessions first (earliest first)
- Then past sessions (most recent first)

---

### 10. Get Patient Statistics
**Endpoint:** `GET /api/patients/stats/{patient_id}`

**Response (200 OK):**
```json
{
  "patient_id": "507f1f77bcf86cd799439011",
  "total_sessions": 6,
  "completed_sessions": 5,
  "pending_sessions": 1,
  "cancelled_sessions": 0,
  "assigned_doctors": 2,
  "total_emotions_detected": 120,
  "registration_date": "2024-01-15T10:30:00.000Z",
  "last_activity_date": "2024-02-28T15:30:00.000Z"
}
```

---

## Search & Profile Endpoints

### 11. Search Patients
**Endpoint:** `GET /api/patients/search/`

**Query Parameters:**
- `query` (required): Search term (name or email) - minimum 1 character
- `limit` (default: 20, max: 100): Maximum results

**Response (200 OK):**
```json
{
  "total_results": 3,
  "patients": [
    {
      "id": "507f1f77bcf86cd799439011",
      "first_name": "John",
      "last_name": "Doe",
      "email": "john.doe@example.com",
      "phone": "+1234567890",
      "date_of_birth": "1990-01-01",
      "gender": "Male",
      "address": "123 Main Street, City, Country",
      "emergency_contact": "+1987654321",
      "medical_history": "No significant medical history",
      "created_at": "2024-01-15T10:30:00.000Z",
      "updated_at": "2024-01-15T10:30:00.000Z",
      "is_active": true,
      "assigned_doctors": ["507f1f77bcf86cd799439012"]
    }
  ]
}
```

---

### 12. Get Complete Patient Profile
**Endpoint:** `GET /api/patients/profile/{patient_id}`

**Response (200 OK):**
```json
{
  "patient_info": {
    "id": "507f1f77bcf86cd799439011",
    "first_name": "John",
    "last_name": "Doe",
    "email": "john.doe@example.com",
    "phone": "+1234567890",
    "date_of_birth": "1990-01-01",
    "gender": "Male",
    "address": "123 Main Street, City, Country",
    "emergency_contact": "+1987654321",
    "medical_history": "No significant medical history",
    "created_at": "2024-01-15T10:30:00.000Z",
    "updated_at": "2024-01-15T10:30:00.000Z",
    "is_active": true,
    "assigned_doctors": ["507f1f77bcf86cd799439012"]
  },
  "upcoming_sessions": [
    {
      "session_id": "507f1f77bcf86cd799439020",
      "doctor_name": "Dr. Smith",
      "doctor_id": "507f1f77bcf86cd799439012",
      "session_date": "2024-03-05T14:00:00.000Z",
      "session_status": "pending",
      "duration_minutes": 60,
      "emotion_summary": null,
      "is_upcoming": true
    }
  ],
  "past_sessions": [
    {
      "session_id": "507f1f77bcf86cd799439019",
      "doctor_name": "Dr. Johnson",
      "doctor_id": "507f1f77bcf86cd799439013",
      "session_date": "2024-02-28T15:30:00.000Z",
      "session_status": "completed",
      "duration_minutes": 45,
      "emotion_summary": {
        "Happy": 25,
        "Neutral": 15,
        "Sad": 5
      },
      "is_upcoming": false
    }
  ],
  "assigned_doctors": [
    {
      "doctor_id": "507f1f77bcf86cd799439012",
      "full_name": "Dr. Smith",
      "specialization": "Psychology",
      "email": "dr.smith@hospital.com"
    },
    {
      "doctor_id": "507f1f77bcf86cd799439013",
      "full_name": "Dr. Johnson",
      "specialization": "Psychiatry",
      "email": "dr.johnson@hospital.com"
    }
  ],
  "account_stats": {
    "patient_id": "507f1f77bcf86cd799439011",
    "total_sessions": 6,
    "completed_sessions": 5,
    "pending_sessions": 1,
    "cancelled_sessions": 0,
    "assigned_doctors": 2,
    "total_emotions_detected": 120,
    "registration_date": "2024-01-15T10:30:00.000Z",
    "last_activity_date": "2024-02-28T15:30:00.000Z"
  }
}
```

**This is the most comprehensive endpoint combining:**
- Patient profile information
- Upcoming sessions (sorted by date)
- Past sessions (sorted by most recent)
- Assigned doctors with details
- Account statistics

---

### 13. Get Patient Count
**Endpoint:** `GET /api/patients/stats/count`

**Response (200 OK):**
```json
{
  "total_patients": 42
}
```

---

## Error Responses

All endpoints return appropriate HTTP status codes and error details:

### 400 Bad Request
```json
{
  "error": "Passwords do not match",
  "status_code": 400,
  "timestamp": "2024-03-01T10:30:00.000Z"
}
```

### 401 Unauthorized
```json
{
  "error": "Invalid email or password",
  "status_code": 401,
  "timestamp": "2024-03-01T10:30:00.000Z"
}
```

### 403 Forbidden
```json
{
  "error": "Patient account is inactive",
  "status_code": 403,
  "timestamp": "2024-03-01T10:30:00.000Z"
}
```

### 404 Not Found
```json
{
  "error": "Patient not found",
  "status_code": 404,
  "timestamp": "2024-03-01T10:30:00.000Z"
}
```

### 500 Internal Server Error
```json
{
  "error": "Internal server error",
  "detail": "Details about the error",
  "timestamp": "2024-03-01T10:30:00.000Z"
}
```

---

## Common Usage Flows

### 1. Patient Registration & Login Flow
```
1. POST /api/patients/register (with registration data)
2. POST /api/patients/login (with email and password)
3. Store patient_id from login response
```

### 2. Patient Dashboard View Flow
```
1. POST /api/patients/login (authenticate)
2. GET /api/patients/dashboard/{patient_id} (get overview)
3. GET /api/patients/sessions/{patient_id} (view all sessions)
4. GET /api/patients/stats/{patient_id} (view statistics)
```

### 3. Patient Profile Update Flow
```
1. GET /api/patients/{patient_id} (view current profile)
2. PUT /api/patients/update/{patient_id} (update fields)
3. GET /api/patients/profile/{patient_id} (view complete profile)
```

### 4. Complete Profile Retrieval
```
1. GET /api/patients/profile/{patient_id} (single call for all data)
   - Contains patient info, sessions, doctors, and stats
```

---

## Notes

- All timestamps are in ISO 8601 format (UTC)
- Patient IDs are MongoDB ObjectIds (24-character hex strings)
- Session data is populated by the emotion detection system
- Soft delete marks accounts as inactive without removing data
- Search queries are case-insensitive
- Password hashing should be implemented in production (currently using plain text for demo)
