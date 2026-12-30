# 👥 Patient Routes Extended Testing Guide

## 📌 Base URL
```
http://localhost:8000/api/patients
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

## 📋 Sample Test Data

### Test Patients (for POST requests)

**Patient 1:**
```json
{
  "first_name": "John",
  "last_name": "Doe",
  "email": "john.doe@healthapp.com",
  "password": "SecurePassword123!",
  "phone": "+1-555-0101",
  "date_of_birth": "1990-05-15",
  "gender": "Male",
  "address": "123 Main Street, Springfield, IL 62701"
}
```

**Patient 2:**
```json
{
  "first_name": "Sarah",
  "last_name": "Johnson",
  "email": "sarah.johnson@healthapp.com",
  "password": "SecurePassword456!",
  "phone": "+1-555-0102",
  "date_of_birth": "1988-08-22",
  "gender": "Female",
  "address": "456 Oak Avenue, Chicago, IL 60601"
}
```

**Patient 3:**
```json
{
  "first_name": "Michael",
  "last_name": "Chen",
  "email": "michael.chen@healthapp.com",
  "password": "SecurePassword789!",
  "phone": "+1-555-0103",
  "date_of_birth": "1995-03-10",
  "gender": "Male",
  "address": "789 Pine Road, Evanston, IL 60202"
}
```

---

## 🔐 1. AUTHENTICATION & REGISTRATION

### 1.1 Register New Patient
**Endpoint:** `POST /api/patients/register`

**Purpose:** Create a new patient account

**Request:**
```bash
curl -X POST "http://localhost:8000/api/patients/register" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "John",
    "last_name": "Doe",
    "email": "john.doe@healthapp.com",
    "password": "SecurePassword123!",
    "confirm_password": "SecurePassword123!",
    "phone": "+1-555-0101",
    "date_of_birth": "1990-05-15",
    "gender": "Male",
    "address": "123 Main Street, Springfield, IL 62701"
  }'
```

**Parameters:**
- `first_name` (string, required) - Patient's first name (min 2 characters)
- `last_name` (string, required) - Patient's last name (min 2 characters)
- `email` (string, required) - Valid email address (must be unique)
- `password` (string, required) - Password
- `confirm_password` (string, required) - Must match password
- `phone` (string, optional) - Contact phone number
- `date_of_birth` (string, optional) - ISO date format (YYYY-MM-DD)
- `gender` (string, optional) - Male, Female, Other
- `address` (string, optional) - Full address

**Response (Success - 201):**
```json
{
  "success": true,
  "message": "Patient registered successfully",
  "patient_id": "507f1f77bcf86cd799439011",
  "email": "john.doe@healthapp.com"
}
```

**Response (Error - Email Already Exists):**
```json
{
  "detail": "Patient with this email already exists"
}
```

**Response (Error - Password Mismatch):**
```json
{
  "detail": "Passwords do not match"
}
```

---

### 1.2 Patient Login
**Endpoint:** `POST /api/patients/login`

**Purpose:** Authenticate patient and retrieve account details

**Request:**
```bash
curl -X POST "http://localhost:8000/api/patients/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john.doe@healthapp.com",
    "password": "SecurePassword123!"
  }'
```

**Parameters:**
- `email` (string, required) - Patient email address
- `password` (string, required) - Patient password

**Response (Success - 200):**
```json
{
  "success": true,
  "message": "Login successful",
  "patient_id": "507f1f77bcf86cd799439011",
  "first_name": "John",
  "email": "john.doe@healthapp.com",
  "has_assigned_doctors": true
}
```

**Response (Error - Invalid Credentials):**
```json
{
  "detail": "Invalid email or password"
}
```

---

## 📊 2. PATIENT PROFILE MANAGEMENT

### 2.1 Get Patient Details
**Endpoint:** `GET /api/patients/{patient_id}`

**Purpose:** Retrieve specific patient's information

**Request:**
```bash
curl -X GET "http://localhost:8000/api/patients/507f1f77bcf86cd799439011"
```

**Response (Success - 200):**
```json
{
  "patient_id": "507f1f77bcf86cd799439011",
  "first_name": "John",
  "last_name": "Doe",
  "email": "john.doe@healthapp.com",
  "phone": "+1-555-0101",
  "date_of_birth": "1990-05-15",
  "gender": "Male",
  "address": "123 Main Street, Springfield, IL 62701",
  "account_created": "2026-03-01T10:30:00Z",
  "last_login": "2026-03-08T14:25:00Z",
  "is_active": true
}
```

**Response (Error - Patient Not Found):**
```json
{
  "detail": "Patient not found"
}
```

---

### 2.2 Update Patient Profile
**Endpoint:** `PUT /api/patients/update/{patient_id}`

**Purpose:** Update patient's personal information

**Request:**
```bash
curl -X PUT "http://localhost:8000/api/patients/update/507f1f77bcf86cd799439011" \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "+1-555-0199",
    "address": "999 Elm Street, Springfield, IL 62702",
    "gender": "Male"
  }'
```

**Parameters (all optional):**
- `first_name` (string) - First name
- `last_name` (string) - Last name
- `phone` (string) - Phone number
- `date_of_birth` (string) - ISO date format
- `gender` (string) - Gender
- `address` (string) - Address

**Response (Success - 200):**
```json
{
  "success": true,
  "message": "Profile updated successfully",
  "patient_id": "507f1f77bcf86cd799439011",
  "updated_fields": ["phone", "address"]
}
```

---

### 2.3 Get Complete Patient Profile with Sessions
**Endpoint:** `GET /api/patients/profile/{patient_id}`

**Purpose:** Get full patient profile including sessions and medical history

**Request:**
```bash
curl -X GET "http://localhost:8000/api/patients/profile/507f1f77bcf86cd799439011"
```

**Response (Success - 200):**
```json
{
  "patient_id": "507f1f77bcf86cd799439011",
  "first_name": "John",
  "last_name": "Doe",
  "email": "john.doe@healthapp.com",
  "phone": "+1-555-0101",
  "date_of_birth": "1990-05-15",
  "gender": "Male",
  "address": "123 Main Street, Springfield, IL 62701",
  "account_created": "2026-03-01T10:30:00Z",
  "last_login": "2026-03-08T14:25:00Z",
  "is_active": true,
  "assigned_doctors": [
    {
      "doctor_id": "507f1f77bcf86cd799439010",
      "doctor_name": "Dr. Sarah Johnson",
      "specialty": "Psychology"
    }
  ],
  "total_sessions": 12,
  "recent_sessions": [
    {
      "session_id": "507f191e810c19729de860ea",
      "session_date": "2026-03-08T14:00:00Z",
      "doctor_name": "Dr. Sarah Johnson",
      "status": "completed"
    }
  ]
}
```

---

## 🔑 3. PASSWORD & SECURITY

### 3.1 Change Password
**Endpoint:** `POST /api/patients/change-password/{patient_id}`

**Purpose:** Update patient's password

**Request:**
```bash
curl -X POST "http://localhost:8000/api/patients/change-password/507f1f77bcf86cd799439011" \
  -H "Content-Type: application/json" \
  -d '{
    "old_password": "SecurePassword123!",
    "new_password": "NewSecurePassword456!",
    "confirm_password": "NewSecurePassword456!"
  }'
```

**Parameters:**
- `old_password` (string, required) - Current password
- `new_password` (string, required) - New password
- `confirm_password` (string, required) - Confirmation of new password

**Response (Success - 200):**
```json
{
  "success": true,
  "message": "Password changed successfully"
}
```

**Response (Error - Wrong Current Password):**
```json
{
  "detail": "Current password is incorrect"
}
```

---

### 3.2 Reset Password (Forgot Password)
**Endpoint:** `POST /api/patients/recovery/reset-password`

**Purpose:** Request password reset via email

**Request:**
```bash
curl -X POST "http://localhost:8000/api/patients/recovery/reset-password" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john.doe@healthapp.com"
  }'
```

**Parameters:**
- `email` (string, required) - Patient email address

**Response (Success - 200):**
```json
{
  "success": true,
  "message": "Password reset link sent to email"
}
```

---

## 👥 4. PATIENT LIST & SEARCH

### 4.1 Get All Patients
**Endpoint:** `GET /api/patients/`

**Purpose:** Retrieve list of all active patients (admin/doctor view)

**Request:**
```bash
curl -X GET "http://localhost:8000/api/patients/" \
  -H "Content-Type: application/json" \
  -G \
  -d "skip=0" \
  -d "limit=10"
```

**Query Parameters:**
- `skip` (integer, optional, default=0) - Number to skip for pagination
- `limit` (integer, optional, default=10) - Max results per page

**Response (Success - 200):**
```json
{
  "total": 25,
  "patients": [
    {
      "patient_id": "507f1f77bcf86cd799439011",
      "first_name": "John",
      "last_name": "Doe",
      "email": "john.doe@healthapp.com",
      "phone": "+1-555-0101",
      "date_of_birth": "1990-05-15",
      "gender": "Male",
      "account_created": "2026-03-01T10:30:00Z",
      "is_active": true
    },
    {
      "patient_id": "507f1f77bcf86cd799439012",
      "first_name": "Sarah",
      "last_name": "Johnson",
      "email": "sarah.johnson@healthapp.com",
      "phone": "+1-555-0102",
      "date_of_birth": "1988-08-22",
      "gender": "Female",
      "account_created": "2026-03-02T11:45:00Z",
      "is_active": true
    }
  ]
}
```

---

### 4.2 Search Patients
**Endpoint:** `GET /api/patients/search`

**Purpose:** Search patients by name or email

**Request:**
```bash
curl -X GET "http://localhost:8000/api/patients/search" \
  -H "Content-Type: application/json" \
  -G \
  -d "query=John" \
  -d "skip=0" \
  -d "limit=10"
```

**Query Parameters:**
- `query` (string, required) - Search by name (first/last) or email
- `skip` (integer, optional, default=0) - Pagination skip
- `limit` (integer, optional, default=10) - Results limit

**Response (Success - 200):**
```json
{
  "total": 2,
  "results": [
    {
      "patient_id": "507f1f77bcf86cd799439011",
      "first_name": "John",
      "last_name": "Doe",
      "email": "john.doe@healthapp.com",
      "phone": "+1-555-0101",
      "date_of_birth": "1990-05-15",
      "gender": "Male",
      "account_created": "2026-03-01T10:30:00Z",
      "is_active": true
    },
    {
      "patient_id": "507f1f77bcf86cd799439013",
      "first_name": "John",
      "last_name": "Smith",
      "email": "john.smith@healthapp.com",
      "phone": "+1-555-0105",
      "date_of_birth": "1992-11-30",
      "gender": "Male",
      "account_created": "2026-03-03T09:20:00Z",
      "is_active": true
    }
  ]
}
```

---

## 📅 5. PATIENT SESSIONS & DASHBOARD

### 5.1 Get Patient Dashboard
**Endpoint:** `GET /api/patients/dashboard/{patient_id}`

**Purpose:** Get patient's dashboard with key information and statistics

**Request:**
```bash
curl -X GET "http://localhost:8000/api/patients/dashboard/507f1f77bcf86cd799439011"
```

**Response (Success - 200):**
```json
{
  "patient_name": "John Doe",
  "total_sessions": 12,
  "upcoming_sessions": 3,
  "completed_sessions": 9,
  "assigned_doctors": 2,
  "total_emotions_tracked": 245,
  "most_frequent_emotion": "Happy",
  "emotional_trend": "improving",
  "account_status": "active",
  "member_since": "2026-03-01"
}
```

---

### 5.2 Get All Sessions (Past and Upcoming)
**Endpoint:** `GET /api/patients/{patient_id}/sessions`

**Purpose:** Get all sessions for a patient

**Request:**
```bash
curl -X GET "http://localhost:8000/api/patients/507f1f77bcf86cd799439011/sessions" \
  -H "Content-Type: application/json" \
  -G \
  -d "include_past=true" \
  -d "skip=0" \
  -d "limit=20"
```

**Query Parameters:**
- `include_past` (boolean, optional, default=true) - Include past sessions
- `skip` (integer, optional, default=0) - Pagination skip
- `limit` (integer, optional, default=20) - Results limit

**Response (Success - 200):**
```json
{
  "total": 12,
  "past_sessions": [
    {
      "session_id": "507f191e810c19729de860e9",
      "session_date": "2026-02-28T14:00:00Z",
      "doctor_name": "Dr. Sarah Johnson",
      "duration_minutes": 60,
      "status": "completed",
      "notes_count": 2,
      "emotions_tracked": 45
    }
  ],
  "upcoming_sessions": [
    {
      "session_id": "507f191e810c19729de860ea",
      "session_date": "2026-03-15T14:00:00Z",
      "doctor_name": "Dr. Sarah Johnson",
      "duration_minutes": 60,
      "status": "scheduled",
      "notes_count": 0,
      "emotions_tracked": 0
    }
  ]
}
```

---

### 5.3 Get Patient Statistics
**Endpoint:** `GET /api/patients/{patient_id}/stats`

**Purpose:** Get detailed statistics about patient's account and progress

**Request:**
```bash
curl -X GET "http://localhost:8000/api/patients/507f1f77bcf86cd799439011/stats"
```

**Response (Success - 200):**
```json
{
  "patient_id": "507f1f77bcf86cd799439011",
  "patient_name": "John Doe",
  "member_since": "2026-03-01",
  "total_sessions": 12,
  "completed_sessions": 9,
  "upcoming_sessions": 3,
  "cancelled_sessions": 0,
  "total_session_minutes": 720,
  "average_session_duration": 60,
  "assigned_doctors": 2,
  "emotions_tracked": 245,
  "emotion_distribution": {
    "Happy": 95,
    "Excited": 45,
    "Thoughtful": 60,
    "Sad": 20,
    "Confused": 15,
    "Angry": 10
  },
  "emotional_trend": "improving",
  "last_session": "2026-03-08T14:00:00Z",
  "next_session": "2026-03-15T14:00:00Z"
}
```

---

## 🗑️ 6. PATIENT ACCOUNT MANAGEMENT

### 6.1 Soft Delete Patient
**Endpoint:** `DELETE /api/patients/softDelete/{patient_id}`

**Purpose:** Mark patient account as inactive (soft delete)

**Request:**
```bash
curl -X DELETE "http://localhost:8000/api/patients/softDelete/507f1f77bcf86cd799439011"
```

**Response (Success - 200):**
```json
{
  "success": true,
  "message": "Patient account deactivated",
  "patient_id": "507f1f77bcf86cd799439011"
}
```

**Response (Error - Not Found):**
```json
{
  "detail": "Patient not found"
}
```

---

## 🐛 ERROR HANDLING

### Common Error Responses

**400 - Bad Request:**
```json
{
  "detail": "Invalid request data or missing required fields"
}
```

**401 - Unauthorized:**
```json
{
  "detail": "Invalid credentials or unauthorized access"
}
```

**404 - Not Found:**
```json
{
  "detail": "Patient not found"
}
```

**409 - Conflict (Email Already Exists):**
```json
{
  "detail": "Patient with this email already exists"
}
```

**422 - Validation Error:**
```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "invalid email format",
      "type": "value_error.email"
    }
  ]
}
```

**500 - Internal Server Error:**
```json
{
  "detail": "Internal server error - [error details]"
}
```

---

## 📝 TESTING CHECKLIST

### Authentication & Registration
- [ ] Register new patient successfully
- [ ] Registration fails with duplicate email
- [ ] Registration fails with mismatched passwords
- [ ] Login with correct credentials
- [ ] Login fails with incorrect credentials
- [ ] Login fails with non-existent email

### Profile Management
- [ ] Get patient details works
- [ ] Update patient profile works
- [ ] Get complete profile with sessions works
- [ ] Change password works
- [ ] Change password fails with wrong old password
- [ ] Password reset request works

### Patient Search & List
- [ ] Get all patients (with pagination)
- [ ] Search patients by name
- [ ] Search patients by email
- [ ] Search returns correct results

### Dashboard & Sessions
- [ ] Get dashboard shows correct statistics
- [ ] Get all sessions works
- [ ] Sessions separated correctly into past/upcoming
- [ ] Get patient stats shows all metrics
- [ ] Emotion distribution calculated correctly

### Account Management
- [ ] Soft delete patient works
- [ ] Deleted patient is marked inactive
- [ ] Can't login after deletion (if enforced)

---

## 🔗 Related Documentation
- [EMOTION_API_TESTING.md](./EMOTION_API_TESTING.md) - Emotion Detection API
- [SESSION_ROUTES_TESTING.md](./SESSION_ROUTES_TESTING.md) - Session Management API
- [TESTING_APIS_COMPLETE.md](./TESTING_APIS_COMPLETE.md) - Complete Patient API Guide
