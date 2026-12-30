# Postman Collection Guide - Patient Routes API Testing

## 📥 How to Import the Collection

### Method 1: Direct Import (Easiest)
1. Open Postman
2. Click **"Import"** button (top-left)
3. Select **"Upload Files"** tab
4. Choose `Postman_Patient_Routes_Collection.json`
5. Click **"Import"**

### Method 2: API Link
1. Copy the collection file content
2. In Postman: **File → Import → Paste Raw Text**
3. Paste the JSON and click **"Import"**

### Method 3: Use Environment Variables
1. Import the collection
2. Edit `{{patient_id}}` variable with actual ID from login response
3. Use `{{base_url}}` for dynamic base URL

---

## 🧪 Testing Workflow

### Step 1: Register a New Patient
**Endpoint:** `POST /api/patients/register`

**Use this request:** "1. Register Patient"

**Test Data Provided:**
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

**Expected Response (201 Created):**
```json
{
  "success": true,
  "message": "Patient registered successfully",
  "patient_id": "507f1f77bcf86cd799439011",
  "email": "john.doe@example.com"
}
```

✅ **IMPORTANT:** Save the `patient_id` from response!

---

### Step 2: Login Patient
**Endpoint:** `POST /api/patients/login`

**Use this request:** "3. Login Patient"

**Test Data:**
```json
{
  "email": "john.doe@example.com",
  "password": "password123"
}
```

**Expected Response (200 OK):**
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

✅ **Note:** Store this `patient_id` for all next requests!

---

### Step 3: Get Patient Profile (Complete Data)
**Endpoint:** `GET /api/patients/profile/{patient_id}`

**Use this request:** "12. Get Complete Patient Profile (★ RECOMMENDED)"

**Replace `{patient_id}` with actual ID from Step 2**

**Expected Response (200 OK):**
```json
{
  "patient_info": {
    "id": "507f1f77bcf86cd799439011",
    "first_name": "John",
    "last_name": "Doe",
    "email": "john.doe@example.com",
    "phone": "+1234567890",
    "date_of_birth": "1990-01-15",
    "gender": "Male",
    "address": "123 Main Street, New York, NY 10001",
    "emergency_contact": "+1987654321",
    "medical_history": "No significant medical history",
    "created_at": "2024-03-01T10:30:00.000Z",
    "updated_at": "2024-03-01T10:30:00.000Z",
    "is_active": true,
    "assigned_doctors": []
  },
  "upcoming_sessions": [],
  "past_sessions": [],
  "assigned_doctors": [],
  "account_stats": {
    "patient_id": "507f1f77bcf86cd799439011",
    "total_sessions": 0,
    "completed_sessions": 0,
    "pending_sessions": 0,
    "cancelled_sessions": 0,
    "assigned_doctors": 0,
    "total_emotions_detected": 0,
    "registration_date": "2024-03-01T10:30:00.000Z",
    "last_activity_date": null
  }
}
```

---

## 📋 Quick Reference: All Endpoints

### Authentication (Replace `{patient_id}` with actual ID)
| # | Method | Endpoint | Purpose |
|---|--------|----------|---------|
| 1 | POST | `/api/patients/register` | Register new patient |
| 2 | POST | `/api/patients/register` | Register minimal data |
| 3 | POST | `/api/patients/login` | Login patient |
| 3b | POST | `/api/patients/login` | Test wrong password |

### Patient Management
| # | Method | Endpoint | Purpose |
|---|--------|----------|---------|
| 4 | GET | `/api/patients/{patient_id}` | Get patient details |
| 5 | GET | `/api/patients/` | List all patients |
| 6 | PUT | `/api/patients/update/{patient_id}` | Update profile |
| 6b | PUT | `/api/patients/update/{patient_id}` | Update all fields |
| 7 | POST | `/api/patients/change-password/{patient_id}` | Change password |
| 8 | DELETE | `/api/patients/softDelete/{patient_id}` | Delete account |

### Dashboard & Analytics
| # | Method | Endpoint | Purpose |
|---|--------|----------|---------|
| 9 | GET | `/api/patients/dashboard/{patient_id}` | Dashboard overview |
| 10 | GET | `/api/patients/sessions/{patient_id}` | All sessions |
| 11 | GET | `/api/patients/stats/{patient_id}` | Account statistics |

### Profile & Search
| # | Method | Endpoint | Purpose |
|---|--------|----------|---------|
| 12 | GET | `/api/patients/profile/{patient_id}` | Complete profile ⭐ |
| 13 | GET | `/api/patients/search/` | Search patients |
| 13b | GET | `/api/patients/search/` | Search by email |
| 14 | GET | `/api/patients/stats/count` | Total patient count |

---

## 🧪 Test Data Sets

### Test User 1: Full Profile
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

### Test User 2: Minimal Profile
```json
{
  "first_name": "Jane",
  "last_name": "Smith",
  "email": "jane.smith@example.com",
  "password": "secure123",
  "confirm_password": "secure123"
}
```

### Test User 3: Medical History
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
  "medical_history": "Asthma (managed), Migraine history, Diabetes Type 2"
}
```

### Test User 4: Female Patient
```json
{
  "first_name": "Sarah",
  "last_name": "Williams",
  "email": "sarah.williams@example.com",
  "password": "sarah2024",
  "confirm_password": "sarah2024",
  "phone": "+1777888999",
  "date_of_birth": "1992-07-10",
  "gender": "Female",
  "address": "789 Pine Street, Chicago, IL 60601",
  "emergency_contact": "+1444555666",
  "medical_history": "None"
}
```

---

## 🔄 Test Scenarios

### Scenario 1: Full Patient Journey
1. **Register** → "1. Register Patient" → Copy `patient_id`
2. **Login** → "3. Login Patient" → Verify credentials
3. **View Profile** → "12. Get Complete Patient Profile" → See all data
4. **Update Profile** → "6. Update Patient Profile" → Change phone/address
5. **Change Password** → "7. Change Password" → Update password
6. **View Dashboard** → "9. Get Patient Dashboard" → See overview

### Scenario 2: Search & List
1. **List All** → "5. List All Patients" → Paginate with skip/limit
2. **Get Count** → "14. Get Total Patient Count" → See total
3. **Search** → "13. Search Patients" → Find by name
4. **Search Email** → "13b. Search Patients by Email" → Find by email

### Scenario 3: Error Testing
1. **Duplicate Email** → "Test: Duplicate Email" → Should get 400 error
2. **Wrong Password** → "3b. Login Wrong Password" → Should get 401 error
3. **Invalid ID** → "Test: Invalid Patient ID" → Should get 400 error
4. **Not Found** → "Test: Non-existent Patient" → Should get 404 error

---

## 🔐 Important Notes

### Replacing Patient IDs
All requests with `{patient_id}` use this example ID:
```
507f1f77bcf86cd799439011
```

**To use your own patient:**
1. Register new patient → Copy `patient_id` from response
2. Find-Replace in Postman: `507f1f77bcf86cd799439011` → Your patient_id
3. OR manually edit each URL

### Using Environment Variables
1. Create Postman Environment variable `patient_id`
2. Replace all `507f1f77bcf86cd799439011` with `{{patient_id}}`
3. Update `patient_id` in environment after login

### Base URL
All URLs use: `http://localhost:8000`

To change:
1. Go to collection settings
2. Find `base_url` variable
3. Update to your server address

---

## 📊 Expected HTTP Status Codes

| Code | Meaning | Example |
|------|---------|---------|
| 200 | OK | GET requests, successful login |
| 201 | Created | POST register endpoint |
| 204 | No Content | DELETE request |
| 400 | Bad Request | Invalid data, duplicate email |
| 401 | Unauthorized | Wrong password |
| 403 | Forbidden | Inactive account |
| 404 | Not Found | Non-existent patient |
| 500 | Server Error | Database issues |

---

## 🧬 Response Examples

### Successful Registration
```json
{
  "success": true,
  "message": "Patient registered successfully",
  "patient_id": "507f1f77bcf86cd799439011",
  "email": "john.doe@example.com"
}
```

### Successful Login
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

### Error: Duplicate Email
```json
{
  "error": "Patient with this email already exists",
  "status_code": 400,
  "timestamp": "2024-03-01T10:30:00.000Z"
}
```

### Error: Wrong Password
```json
{
  "error": "Invalid email or password",
  "status_code": 401,
  "timestamp": "2024-03-01T10:30:00.000Z"
}
```

---

## 🚀 Quick Test Checklist

- [ ] Start API server: `uvicorn emotion_api:app --reload`
- [ ] Verify server running: `http://localhost:8000/docs`
- [ ] Import Postman collection
- [ ] Register test patient (save patient_id)
- [ ] Login with credentials
- [ ] Get complete profile
- [ ] Update profile
- [ ] Get dashboard
- [ ] List all patients
- [ ] Search patients
- [ ] Change password
- [ ] Test error scenarios

---

## 📞 Troubleshooting

### "Connection refused" error
- ✅ Make sure API server is running
- ✅ Check port 8000 is not in use
- ✅ Verify `http://localhost:8000` is accessible

### "Patient not found" error
- ✅ Use correct patient_id from registration/login
- ✅ Don't use example ID `507f1f77bcf86cd799439011`
- ✅ Copy actual ID from response

### "Invalid ObjectId" error
- ✅ Patient ID must be 24-character hex string
- ✅ Check for typos in patient_id
- ✅ Verify copying full ID from response

### "Email already exists" error
- ✅ Use different email for each test
- ✅ Add timestamp to email: `john.doe+20240301@example.com`
- ✅ Or use test user data from this guide

---

## 💡 Tips & Tricks

### Use Postman Tests
Add test script to validate responses:
```javascript
pm.test("Status is 200", function () {
    pm.response.to.have.status(200);
});

pm.test("Has patient_id", function () {
    var jsonData = pm.response.json();
    pm.expect(jsonData.patient_id).to.exist;
});
```

### Save Response to Environment
```javascript
var jsonData = pm.response.json();
pm.environment.set("patient_id", jsonData.patient_id);
```

### Use Pre-configured Data
All test data is already in collection requests - just click "Send"!

### Monitor Response Time
Check the "Response time" in bottom-right of response panel

---

## 🎯 Recommended Testing Order

1. **Setup**
   - Make sure MongoDB is running
   - Start API server
   - Import collection

2. **Basic Tests**
   - Register patient
   - Login patient
   - Get profile

3. **CRUD Tests**
   - Update patient
   - Change password
   - Delete patient

4. **Analytics Tests**
   - View dashboard
   - View sessions
   - View statistics

5. **Search Tests**
   - Search by name
   - Search by email
   - List all patients

6. **Error Tests**
   - Test duplicate email
   - Test wrong password
   - Test invalid ID

---

Ready to test! 🚀

All 14+ requests are configured with test data and ready to use.
