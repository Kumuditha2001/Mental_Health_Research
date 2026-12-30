# 🧪 Complete Testing APIs Guide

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
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

## 🧑‍💻 Test User Data (Ready to Use)

### User 1 - John Doe
```json
{
  "first_name": "John",
  "last_name": "Doe",
  "email": "john.doe@example.com",
  "password": "password123",
  "phone": "+1234567890",
  "date_of_birth": "1990-05-15",
  "gender": "Male",
  "address": "123 Main St, City"
}
```

### User 2 - Jane Smith
```json
{
  "first_name": "Jane",
  "last_name": "Smith",
  "email": "jane.smith@example.com",
  "password": "password456",
  "phone": "+0987654321",
  "date_of_birth": "1992-08-20",
  "gender": "Female",
  "address": "456 Oak Ave, Town"
}
```

### User 3 - Robert Brown
```json
{
  "first_name": "Robert",
  "last_name": "Brown",
  "email": "robert.brown@example.com",
  "password": "password789",
  "phone": "+1122334455",
  "date_of_birth": "1988-12-10",
  "gender": "Male",
  "address": "789 Pine Rd, County"
}
```

### User 4 - Sarah Johnson
```json
{
  "first_name": "Sarah",
  "last_name": "Johnson",
  "email": "sarah.johnson@example.com",
  "password": "password000",
  "phone": "+5566778899",
  "date_of_birth": "1995-03-25",
  "gender": "Female",
  "address": "321 Elm Way, State"
}
```

---

## 🔐 1. AUTHENTICATION ENDPOINTS

### 1.1 Register Patient
**Endpoint:** `POST /api/patients/register`

**Request:**
```bash
curl -X POST "http://localhost:8000/api/patients/register" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "John",
    "last_name": "Doe",
    "email": "john.doe@example.com",
    "password": "password123",
    "confirm_password": "password123",
    "phone": "+1234567890",
    "date_of_birth": "1990-05-15",
    "gender": "Male",
    "address": "123 Main St, City"
  }'
```

**Response (Success - 201):**
```json
{
  "success": true,
  "message": "Patient registered successfully",
  "patient_id": "507f1f77bcf86cd799439011",
  "email": "john.doe@example.com"
}
```

**Response (Error - 400):**
```json
{
  "detail": "Patient with this email already exists"
}
```

---

### 1.2 Login Patient
**Endpoint:** `POST /api/patients/login`

**Request:**
```bash
curl -X POST "http://localhost:8000/api/patients/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john.doe@example.com",
    "password": "password123"
  }'
```

**Response (Success - 200):**
```json
{
  "success": true,
  "message": "Login successful",
  "patient_id": "507f1f77bcf86cd799439011",
  "first_name": "John",
  "email": "john.doe@example.com",
  "has_assigned_doctors": false
}
```

**Response (Error - 401):**
```json
{
  "detail": "Invalid email or password"
}
```

---

### 1.3 Change Password
**Endpoint:** `POST /api/patients/change-password/{patient_id}`

**Request:**
```bash
curl -X POST "http://localhost:8000/api/patients/change-password/507f1f77bcf86cd799439011" \
  -H "Content-Type: application/json" \
  -d '{
    "old_password": "password123",
    "new_password": "newpassword456",
    "confirm_password": "newpassword456"
  }'
```

**Response (Success - 200):**
```json
{
  "success": true,
  "message": "Password changed successfully"
}
```

---

## 👤 2. PATIENT PROFILE ENDPOINTS

### 2.1 Get Patient Details
**Endpoint:** `GET /api/patients/{patient_id}`

**Request:**
```bash
curl -X GET "http://localhost:8000/api/patients/507f1f77bcf86cd799439011"
```

**Response (200):**
```json
{
  "_id": "507f1f77bcf86cd799439011",
  "first_name": "John",
  "last_name": "Doe",
  "email": "john.doe@example.com",
  "phone": "+1234567890",
  "date_of_birth": "1990-05-15",
  "gender": "Male",
  "address": "123 Main St, City",
  "emergency_contact": "Jane Doe +1111111111",
  "medical_history": "No major health issues",
  "created_at": "2025-03-01T10:30:00",
  "updated_at": "2025-03-01T10:30:00",
  "is_active": true,
  "assigned_doctors": ["doc_001", "doc_002"]
}
```

---

### 2.2 Get Complete Patient Profile (⭐ RECOMMENDED)
**Endpoint:** `GET /api/patients/profile/{patient_id}`

**Request:**
```bash
curl -X GET "http://localhost:8000/api/patients/profile/507f1f77bcf86cd799439011"
```

**Response (200):**
```json
{
  "patient_id": "507f1f77bcf86cd799439011",
  "first_name": "John",
  "last_name": "Doe",
  "email": "john.doe@example.com",
  "phone": "+1234567890",
  "date_of_birth": "1990-05-15",
  "gender": "Male",
  "address": "123 Main St, City",
  "emergency_contact": "Jane Doe +1111111111",
  "medical_history": "No major health issues",
  "created_at": "2025-03-01T10:30:00",
  "updated_at": "2025-03-01T10:30:00",
  "is_active": true,
  "assigned_doctors": ["doc_001", "doc_002"],
  "upcoming_sessions": [
    {
      "session_id": "sess_001",
      "doctor_name": "Dr. Sarah Wilson",
      "doctor_id": "doc_001",
      "session_date": "2025-03-05T14:00:00",
      "session_status": "pending",
      "duration_minutes": 60
    }
  ],
  "past_sessions": [
    {
      "session_id": "sess_002",
      "doctor_name": "Dr. James Chen",
      "doctor_id": "doc_002",
      "session_date": "2025-02-28T10:00:00",
      "session_status": "completed",
      "duration_minutes": 45,
      "emotion_summary": {
        "average_mood": 7.2,
        "detected_emotions": ["calm", "focused"]
      }
    }
  ]
}
```

---

### 2.3 Update Patient Profile
**Endpoint:** `PUT /api/patients/update/{patient_id}`

**Request:**
```bash
curl -X PUT "http://localhost:8000/api/patients/update/507f1f77bcf86cd799439011" \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "+9999999999",
    "address": "999 New Street, New City",
    "emergency_contact": "Updated Contact +2222222222",
    "medical_history": "Slight hypertension, managed"
  }'
```

**Response (200):**
```json
{
  "success": true,
  "message": "Patient updated successfully",
  "patient_id": "507f1f77bcf86cd799439011"
}
```

---

### 2.4 Delete Patient (Soft Delete)
**Endpoint:** `DELETE /api/patients/softDelete/{patient_id}`

**Request:**
```bash
curl -X DELETE "http://localhost:8000/api/patients/softDelete/507f1f77bcf86cd799439011"
```

**Response (200):**
```json
{
  "success": true,
  "message": "Patient account deleted successfully"
}
```

---

## 📊 3. DASHBOARD & ANALYTICS ENDPOINTS

### 3.1 Get Patient Dashboard
**Endpoint:** `GET /api/patients/dashboard/{patient_id}`

**Request:**
```bash
curl -X GET "http://localhost:8000/api/patients/dashboard/507f1f77bcf86cd799439011"
```

**Response (200):**
```json
{
  "patient_id": "507f1f77bcf86cd799439011",
  "full_name": "John Doe",
  "email": "john.doe@example.com",
  "total_sessions": 8,
  "upcoming_sessions": 2,
  "completed_sessions": 6,
  "assigned_doctors": 2,
  "member_since": "2025-01-15",
  "last_session": "2025-02-28T10:00:00",
  "average_mood": 7.1,
  "recent_emotions": ["happy", "calm", "focused"],
  "progress_metric": 0.78,
  "next_appointment": {
    "date": "2025-03-05T14:00:00",
    "doctor_name": "Dr. Sarah Wilson",
    "duration_minutes": 60
  }
}
```

---

### 3.2 Get Patient Sessions
**Endpoint:** `GET /api/patients/sessions/{patient_id}`

**Request:**
```bash
curl -X GET "http://localhost:8000/api/patients/sessions/507f1f77bcf86cd799439011"
```

**Response (200):**
```json
{
  "patient_id": "507f1f77bcf86cd799439011",
  "total_sessions": 8,
  "upcoming_sessions": 2,
  "completed_sessions": 6,
  "sessions": [
    {
      "session_id": "sess_001",
      "doctor_name": "Dr. Sarah Wilson",
      "doctor_id": "doc_001",
      "session_date": "2025-03-05T14:00:00",
      "session_status": "pending",
      "duration_minutes": 60,
      "emotion_summary": null,
      "is_upcoming": true
    },
    {
      "session_id": "sess_002",
      "doctor_name": "Dr. James Chen",
      "doctor_id": "doc_002",
      "session_date": "2025-02-28T10:00:00",
      "session_status": "completed",
      "duration_minutes": 45,
      "emotion_summary": {
        "average_mood": 7.2,
        "detected_emotions": ["calm", "focused"]
      },
      "is_upcoming": false
    }
  ]
}
```

---

### 3.3 Get Patient Statistics
**Endpoint:** `GET /api/patients/stats/{patient_id}`

**Request:**
```bash
curl -X GET "http://localhost:8000/api/patients/stats/507f1f77bcf86cd799439011"
```

**Response (200):**
```json
{
  "patient_id": "507f1f77bcf86cd799439011",
  "first_name": "John",
  "last_name": "Doe",
  "email": "john.doe@example.com",
  "total_sessions": 8,
  "completed_sessions": 6,
  "upcoming_sessions": 2,
  "assigned_doctors": 2,
  "average_session_duration": 50.5,
  "member_since": "2025-01-15",
  "last_session_date": "2025-02-28T10:00:00",
  "average_mood_score": 7.1,
  "most_common_emotions": ["calm", "happy", "focused"],
  "account_status": "active",
  "engagement_score": 0.85
}
```

---

## 🔍 4. SEARCH & LIST ENDPOINTS

### 4.1 Search Patients
**Endpoint:** `GET /api/patients/search?query={query}&limit={limit}`

**Request:**
```bash
curl -X GET "http://localhost:8000/api/patients/search?query=john&limit=20"
```

**Response (200):**
```json
{
  "query": "john",
  "total_found": 3,
  "patients": [
    {
      "_id": "507f1f77bcf86cd799439011",
      "first_name": "John",
      "last_name": "Doe",
      "email": "john.doe@example.com",
      "phone": "+1234567890",
      "date_of_birth": "1990-05-15",
      "gender": "Male",
      "address": "123 Main St, City",
      "created_at": "2025-03-01T10:30:00",
      "is_active": true
    },
    {
      "_id": "507f1f77bcf86cd799439012",
      "first_name": "Johnny",
      "last_name": "Smith",
      "email": "johnny.smith@example.com",
      "phone": "+1111111111",
      "date_of_birth": "1993-07-08",
      "gender": "Male",
      "address": "654 Maple Dr, Village",
      "created_at": "2025-02-15T14:20:00",
      "is_active": true
    }
  ]
}
```

---

### 4.2 List All Patients
**Endpoint:** `GET /api/patients?skip={skip}&limit={limit}`

**Request:**
```bash
curl -X GET "http://localhost:8000/api/patients?skip=0&limit=10"
```

**Response (200):**
```json
{
  "total": 45,
  "skip": 0,
  "limit": 10,
  "patients": [
    {
      "_id": "507f1f77bcf86cd799439011",
      "first_name": "John",
      "last_name": "Doe",
      "email": "john.doe@example.com",
      "phone": "+1234567890",
      "date_of_birth": "1990-05-15",
      "gender": "Male",
      "address": "123 Main St, City",
      "created_at": "2025-03-01T10:30:00",
      "updated_at": "2025-03-01T10:30:00",
      "is_active": true,
      "assigned_doctors": ["doc_001", "doc_002"]
    }
  ]
}
```

---

### 4.3 Get Patient Count
**Endpoint:** `GET /api/patients/stats/count`

**Request:**
```bash
curl -X GET "http://localhost:8000/api/patients/stats/count"
```

**Response (200):**
```json
{
  "total_patients": 45,
  "active_patients": 42,
  "inactive_patients": 3,
  "total_sessions": 340,
  "average_mood": 7.3
}
```

---

## ⚡ 5. QUICK TESTING WORKFLOW

### Step 1: Register a Patient
```bash
curl -X POST "http://localhost:8000/api/patients/register" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "John",
    "last_name": "Doe",
    "email": "john.doe@testmail.com",
    "password": "password123",
    "confirm_password": "password123"
  }'
```
**💾 Save the patient_id from response**

### Step 2: Login with Credentials
```bash
curl -X POST "http://localhost:8000/api/patients/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john.doe@testmail.com",
    "password": "password123"
  }'
```

### Step 3: Get Complete Profile
```bash
curl -X GET "http://localhost:8000/api/patients/profile/{patient_id_from_response}"
```

### Step 4: View Dashboard
```bash
curl -X GET "http://localhost:8000/api/patients/dashboard/{patient_id_from_response}"
```

### Step 5: Update Profile
```bash
curl -X PUT "http://localhost:8000/api/patients/update/{patient_id_from_response}" \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "+9876543210",
    "address": "Updated Address"
  }'
```

### Step 6: Get Sessions
```bash
curl -X GET "http://localhost:8000/api/patients/sessions/{patient_id_from_response}"
```

### Step 7: Get Statistics
```bash
curl -X GET "http://localhost:8000/api/patients/stats/{patient_id_from_response}"
```

---

## 📚 Testing Tools Available

### Option 1: Postman Collection (GUI)
- File: `Postman_Patient_Routes_Collection.json`
- Import into Postman and use pre-configured requests
- **Time:** ~2 minutes setup

### Option 2: cURL Commands (Terminal)
- Copy & paste commands from above
- Use in PowerShell, Command Prompt, or Bash
- **Time:** ~1 minute per request

### Option 3: Quick Reference
- File: `QUICK_REFERENCE.md`
- All endpoints in table format
- **Time:** ~30 seconds per request

---

## 📋 API Summary Table

| # | Method | Endpoint | Purpose | Status Code |
|---|--------|----------|---------|-----------|
| 1 | POST | `/register` | Create account | 201 |
| 2 | POST | `/login` | Authenticate | 200 |
| 3 | POST | `/change-password/{id}` | Change password | 200 |
| 4 | GET | `/{id}` | Get patient details | 200 |
| 5 | GET | `/profile/{id}` | ⭐ Complete profile | 200 |
| 6 | PUT | `/update/{id}` | Update profile | 200 |
| 7 | DELETE | `/softDelete/{id}` | Delete account | 200 |
| 8 | GET | `/dashboard/{id}` | Dashboard info | 200 |
| 9 | GET | `/sessions/{id}` | View sessions | 200 |
| 10 | GET | `/stats/{id}` | Patient statistics | 200 |
| 11 | GET | `/search?query={q}` | Search patients | 200 |
| 12 | GET | `/` | List all patients | 200 |
| 13 | GET | `/stats/count` | Total count | 200 |

---

## 🔗 Related Files

- Patient Routes: [api/patient_routes.py](api/patient_routes.py)
- Main App: [app/main.py](app/main.py)
- Documentation: [api/PATIENT_API_DOCUMENTATION.md](api/PATIENT_API_DOCUMENTATION.md)
- Examples: [api/PATIENT_API_EXAMPLES.md](api/PATIENT_API_EXAMPLES.md)
- Postman Guide: [api/POSTMAN_TESTING_GUIDE.md](api/POSTMAN_TESTING_GUIDE.md)
- cURL Guide: [api/CURL_TESTING_GUIDE.md](api/CURL_TESTING_GUIDE.md)

---

## ✅ Implementation Status

| Feature | Status | Details |
|---------|--------|---------|
| Authentication | ✅ Complete | Register, Login, Password Change |
| Patient Management | ✅ Complete | CRUD operations, Soft delete |
| Dashboard | ✅ Complete | Overview, Sessions, Statistics |
| Search | ✅ Complete | By name/email with pagination |
| Database Integration | ✅ Complete | MongoDB with ObjectId |
| Error Handling | ✅ Complete | Comprehensive HTTP exceptions |
| Validation | ✅ Complete | Pydantic models for all inputs |
| Documentation | ✅ Complete | 8+ documentation files |
| Testing Resources | ✅ Complete | Postman, cURL, Quick Reference |

---

## 🚀 Next Steps

1. **Start Server:** Run `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`
2. **Choose Testing Method:** Postman (GUI), cURL (Terminal), or Quick Commands
3. **Register Test User:** Use any test data provided above
4. **Test All Endpoints:** Follow the workflow above
5. **Verify Responses:** Check status codes and response format
6. **Ready for Frontend:** Integration with Flutter app can begin

