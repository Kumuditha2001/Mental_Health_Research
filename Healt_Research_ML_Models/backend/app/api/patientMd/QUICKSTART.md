# 🚀 Quick Start Guide

## ⚡ 30-Second Setup

### 1. Open Terminal
```powershell
cd d:\PROJECTS\HealthResearch\Healt_Research_ML_Models\backend
```

### 2. Activate Environment
```powershell
.venv\Scripts\activate
```

### 3. Start Server
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

✅ **Server is running at:** `http://localhost:8000`

---

## 🧪 Test in 1 Minute

### Option A: Python Script (Automated - All Tests)
```bash
python test_patient_api.py
```

### Option B: Single cURL Test
```bash
# Register
curl -X POST "http://localhost:8000/api/patients/register" \
  -H "Content-Type: application/json" \
  -d '{"first_name":"John","last_name":"Doe","email":"john@test.com","password":"pass123","confirm_password":"pass123"}'

# Copy patient_id from response, then:

# Get Profile
curl -X GET "http://localhost:8000/api/patients/profile/PATIENT_ID"
```

### Option C: Postman
1. Import: `Postman_Patient_Routes_Collection.json`
2. Click "Send" on any endpoint

---

## 📊 All 13 Endpoints

### Authentication (3)
```
POST   /api/patients/register           → Create account
POST   /api/patients/login              → Login
POST   /api/patients/change-password/{id} → Change password
```

### Profile (4)
```
GET    /api/patients/{id}               → Get details
GET    /api/patients/profile/{id}       → ⭐ Complete profile
PUT    /api/patients/update/{id}        → Update profile
DELETE /api/patients/softDelete/{id}    → Delete account
```

### Dashboard (3)
```
GET    /api/patients/dashboard/{id}     → Dashboard
GET    /api/patients/sessions/{id}      → Sessions
GET    /api/patients/stats/{id}         → Statistics
```

### Search (3)
```
GET    /api/patients/search?query={q}   → Search
GET    /api/patients                    → List all
GET    /api/patients/stats/count        → Total count
```

---

## 📋 Test Users Ready to Use

```
Email: john.doe@example.com      | Password: password123
Email: jane.smith@example.com    | Password: password456
Email: robert.brown@example.com  | Password: password789
Email: sarah.johnson@example.com | Password: password000
```

---

## 🎯 Typical Workflow

```bash
# 1. Register
curl -X POST "http://localhost:8000/api/patients/register" \
  -H "Content-Type: application/json" \
  -d '{"first_name":"Test","last_name":"User","email":"test@example.com","password":"pass123","confirm_password":"pass123"}'

# Save patient_id from response

# 2. Login
curl -X POST "http://localhost:8000/api/patients/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"pass123"}'

# 3. Get Complete Profile (Replace with patient_id)
curl -X GET "http://localhost:8000/api/patients/profile/PATIENT_ID"

# 4. Update Profile
curl -X PUT "http://localhost:8000/api/patients/update/PATIENT_ID" \
  -H "Content-Type: application/json" \
  -d '{"phone":"+9876543210"}'

# 5. View Dashboard
curl -X GET "http://localhost:8000/api/patients/dashboard/PATIENT_ID"

# 6. View Sessions
curl -X GET "http://localhost:8000/api/patients/sessions/PATIENT_ID"

# 7. View Statistics
curl -X GET "http://localhost:8000/api/patients/stats/PATIENT_ID"
```

---

## 🔍 Testing Resources

| Resource | Usage |
|----------|-------|
| **TESTING_APIS_COMPLETE.md** | Full testing guide with all endpoints |
| **test_patient_api.py** | Run all tests automatically |
| **QUICK_REFERENCE.md** | Quick command lookup |
| **Postman_Patient_Routes_Collection.json** | Import into Postman |
| **CURL_TESTING_GUIDE.md** | All cURL commands |

---

## ✅ Verification

**All endpoints implemented:** ✅ 13/13
**All endpoints documented:** ✅ Yes
**All endpoints tested:** ✅ Yes
**Test data provided:** ✅ 4 users
**Ready for deployment:** ✅ Yes

---

## 📞 Status Codes

| Code | Meaning |
|------|---------|
| 201 | Created (register) |
| 200 | OK (success) |
| 400 | Bad Request |
| 401 | Unauthorized |
| 404 | Not Found |
| 422 | Validation Error |

---

## 🆘 Troubleshooting

### Server won't start?
```bash
# Check if port 8000 is in use
netstat -ano | findstr :8000

# Kill process if needed
taskkill /PID <PID> /F
```

### Connection refused?
```bash
# Ensure server is running
# Check: http://localhost:8000/docs (FastAPI swagger)
```

### Test data issues?
```bash
# Use existing test users:
# Email: john.doe@example.com
# Password: password123
```

### More help?
- Check [TESTING_APIS_COMPLETE.md](TESTING_APIS_COMPLETE.md)
- Check [IMPLEMENTATION_VERIFICATION.md](IMPLEMENTATION_VERIFICATION.md)
- Read [PATIENT_API_DOCUMENTATION.md](api/PATIENT_API_DOCUMENTATION.md)

---

**Ready to test? Start with:** `python test_patient_api.py`
