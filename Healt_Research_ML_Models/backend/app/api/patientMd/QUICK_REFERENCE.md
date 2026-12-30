# Patient Routes - Quick Reference Card

## 🚀 Quick Start (Copy & Paste)

### 1️⃣ Register Patient
```bash
curl -X POST "http://localhost:8000/api/patients/register" \
  -H "Content-Type: application/json" \
  -d '{"first_name":"John","last_name":"Doe","email":"john@example.com","password":"pass123","confirm_password":"pass123"}'
```

### 2️⃣ Login Patient
```bash
curl -X POST "http://localhost:8000/api/patients/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"john@example.com","password":"pass123"}'
```
**💾 Copy `patient_id` from response**

### 3️⃣ Get Complete Profile (⭐ RECOMMENDED)
```bash
curl -X GET "http://localhost:8000/api/patients/profile/PATIENT_ID"
```

### 4️⃣ Get Dashboard
```bash
curl -X GET "http://localhost:8000/api/patients/dashboard/PATIENT_ID"
```

### 5️⃣ Get All Sessions
```bash
curl -X GET "http://localhost:8000/api/patients/sessions/PATIENT_ID"
```

### 6️⃣ Update Profile
```bash
curl -X PUT "http://localhost:8000/api/patients/update/PATIENT_ID" \
  -H "Content-Type: application/json" \
  -d '{"phone":"+9876543210","address":"456 Oak Ave"}'
```

### 7️⃣ Change Password
```bash
curl -X POST "http://localhost:8000/api/patients/change-password/PATIENT_ID" \
  -H "Content-Type: application/json" \
  -d '{"old_password":"pass123","new_password":"newpass456","confirm_password":"newpass456"}'
```

### 8️⃣ Delete Account
```bash
curl -X DELETE "http://localhost:8000/api/patients/softDelete/PATIENT_ID"
```

### 9️⃣ Search Patients
```bash
curl -X GET "http://localhost:8000/api/patients/search/?query=john&limit=20"
```

### 🔟 Get Statistics
```bash
curl -X GET "http://localhost:8000/api/patients/stats/PATIENT_ID"
```

### 1️⃣1️⃣ List All Patients
```bash
curl -X GET "http://localhost:8000/api/patients/?skip=0&limit=10"
```

### 1️⃣2️⃣ Get Patient Count
```bash
curl -X GET "http://localhost:8000/api/patients/stats/count"
```

---

## 📋 All Endpoints Summary

| # | Method | Endpoint | Key Operation |
|---|--------|----------|---|
| 1 | POST | `/api/patients/register` | Create account |
| 2 | POST | `/api/patients/login` | Authenticate |
| 3 | GET | `/api/patients/profile/{id}` | ⭐ Complete data |
| 4 | GET | `/api/patients/dashboard/{id}` | Quick overview |
| 5 | GET | `/api/patients/sessions/{id}` | View sessions |
| 6 | GET | `/api/patients/stats/{id}` | Statistics |
| 7 | PUT | `/api/patients/update/{id}` | Edit profile |
| 8 | POST | `/api/patients/change-password/{id}` | Change password |
| 9 | DELETE | `/api/patients/softDelete/{id}` | Delete account |
| 10 | GET | `/api/patients/{id}` | Get details |
| 11 | GET | `/api/patients/` | List all |
| 12 | GET | `/api/patients/search/` | Search |
| 13 | GET | `/api/patients/stats/count` | Total count |

---

## 🔄 Typical Workflow

```
Register → Login → Get Profile → Update → Dashboard → Sessions → Stats
```

---

## 🧪 Test Data (Copy & Paste)

### User 1: Full Profile
```json
{
  "first_name": "John",
  "last_name": "Doe",
  "email": "john.doe@example.com",
  "password": "password123",
  "confirm_password": "password123",
  "phone": "+1234567890",
  "date_of_birth": "1990-01-15",
  "gender": "Male",
  "address": "123 Main Street, New York, NY 10001",
  "emergency_contact": "+1987654321",
  "medical_history": "No significant medical history"
}
```

### User 2: Minimal Profile
```json
{
  "first_name": "Jane",
  "last_name": "Smith",
  "email": "jane.smith@example.com",
  "password": "secure123",
  "confirm_password": "secure123"
}
```

### User 3: Medical Info
```json
{
  "first_name": "Robert",
  "last_name": "Johnson",
  "email": "robert.johnson@example.com",
  "password": "robert123",
  "confirm_password": "robert123",
  "phone": "+1555666777",
  "date_of_birth": "1985-03-20",
  "gender": "Male",
  "address": "456 Oak Avenue, Los Angeles, CA 90001",
  "emergency_contact": "+1222333444",
  "medical_history": "Asthma (managed), Migraine history"
}
```

---

## 📊 Response Examples

### ✅ Successful Registration
```json
{
  "success": true,
  "message": "Patient registered successfully",
  "patient_id": "507f1f77bcf86cd799439011",
  "email": "john@example.com"
}
```

### ✅ Successful Login
```json
{
  "success": true,
  "message": "Login successful",
  "patient_id": "507f1f77bcf86cd799439011",
  "first_name": "John",
  "email": "john@example.com",
  "has_assigned_doctors": false
}
```

### ❌ Error: Duplicate Email (400)
```json
{
  "error": "Patient with this email already exists",
  "status_code": 400,
  "timestamp": "2024-03-01T10:30:00.000Z"
}
```

### ❌ Error: Wrong Password (401)
```json
{
  "error": "Invalid email or password",
  "status_code": 401,
  "timestamp": "2024-03-01T10:30:00.000Z"
}
```

---

## 🎯 HTTP Status Codes

| Code | Meaning |
|------|---------|
| 200 | OK ✅ |
| 201 | Created ✅ |
| 204 | No Content ✅ |
| 400 | Bad Request ❌ |
| 401 | Unauthorized ❌ |
| 403 | Forbidden ❌ |
| 404 | Not Found ❌ |
| 500 | Server Error ❌ |

---

## 💻 Base URL

```
http://localhost:8000
```

**All endpoints use `/api/patients` prefix**

---

## 🔧 Important Notes

### Replace These Values
- `PATIENT_ID` → Actual ID from login response
- `john@example.com` → Your test email
- `pass123` → Your test password

### Before Testing
✅ Start API: `uvicorn emotion_api:app --reload`
✅ Check running: `http://localhost:8000/docs`
✅ Have cURL installed

### Recommended Endpoint
**Use** `/api/patients/profile/{id}` **for all data in one request**

---

## 🚀 Fast Test Sequence (1 minute)

```bash
# 1. Register
curl -X POST "http://localhost:8000/api/patients/register" -H "Content-Type: application/json" -d '{"first_name":"Test","last_name":"User","email":"test@example.com","password":"test123","confirm_password":"test123"}'

# 2. Save patient_id from response, then login
curl -X POST "http://localhost:8000/api/patients/login" -H "Content-Type: application/json" -d '{"email":"test@example.com","password":"test123"}'

# 3. Get profile (replace ID)
curl -X GET "http://localhost:8000/api/patients/profile/PATIENT_ID"

# 4. Get dashboard
curl -X GET "http://localhost:8000/api/patients/dashboard/PATIENT_ID"

# 5. Get sessions
curl -X GET "http://localhost:8000/api/patients/sessions/PATIENT_ID"
```

---

## 📝 Postman Alternative

**Don't like cURL?** Use Postman instead:
1. Import `Postman_Patient_Routes_Collection.json`
2. Click "Send" on each request
3. See responses in GUI

See `POSTMAN_TESTING_GUIDE.md` for details

---

## 🐍 Python Quick Test

```python
import requests

BASE = "http://localhost:8000/api/patients"

# Register
r = requests.post(f"{BASE}/register", json={
    "first_name": "John",
    "last_name": "Doe", 
    "email": "john@example.com",
    "password": "pass123",
    "confirm_password": "pass123"
})
patient_id = r.json()["patient_id"]
print(f"Patient ID: {patient_id}")

# Login
r = requests.post(f"{BASE}/login", json={
    "email": "john@example.com",
    "password": "pass123"
})
print(r.json())

# Get profile
r = requests.get(f"{BASE}/profile/{patient_id}")
print(r.json())
```

---

## 📚 More Resources

- **Detailed API Docs**: See `PATIENT_API_DOCUMENTATION.md`
- **Postman Testing**: See `POSTMAN_TESTING_GUIDE.md`
- **Full cURL Guide**: See `CURL_TESTING_GUIDE.md`
- **Integration Info**: See `INTEGRATION_GUIDE.md`

---

## ✅ Verification Checklist

- [ ] API server running on port 8000
- [ ] Can access http://localhost:8000/docs
- [ ] Register a patient successfully
- [ ] Login returns patient_id
- [ ] Get profile works
- [ ] Got this far = All good! 🎉

---

## 🆘 Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| "Connection refused" | Start API: `uvicorn emotion_api:app --reload` |
| "Patient not found" | Use correct patient_id from login response |
| "Email already exists" | Use different email for each test |
| "Invalid ObjectId" | patient_id must be 24 hex characters |
| "Passwords do not match" | Ensure password == confirm_password |

---

**Ready to test!** Start with the Quick Start section above ☝️
