# Patient Routes - cURL Commands Testing Guide

## 🚀 Using cURL to Test Endpoints

cURL is a command-line tool for transferring data using URLs. Perfect for automated testing and scripting.

---

## 📋 Essential cURL Flags

```bash
-X GET/POST/PUT/DELETE    # HTTP method
-H "header: value"        # Add headers
-d '{json}'              # Request body
-L                       # Follow redirects
-w "\n"                  # Add newline to output
-s                       # Silent mode
```

---

## 🔐 Authentication Endpoints

### 1. Register Patient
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
    "date_of_birth": "1990-01-15",
    "gender": "Male",
    "address": "123 Main Street, New York, NY 10001",
    "emergency_contact": "+1987654321",
    "medical_history": "No significant medical history"
  }'
```

**Expected Response:**
```json
{
  "success": true,
  "message": "Patient registered successfully",
  "patient_id": "507f1f77bcf86cd799439011",
  "email": "john.doe@example.com"
}
```

---

### 2. Register with Minimal Data
```bash
curl -X POST "http://localhost:8000/api/patients/register" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Jane",
    "last_name": "Smith",
    "email": "jane.smith@example.com",
    "password": "secure123",
    "confirm_password": "secure123"
  }'
```

---

### 3. Login Patient
```bash
curl -X POST "http://localhost:8000/api/patients/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john.doe@example.com",
    "password": "password123"
  }'
```

**Expected Response:**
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

**💾 Save patient_id for next requests!**

---

### 4. Login with Wrong Password (Error Test)
```bash
curl -X POST "http://localhost:8000/api/patients/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john.doe@example.com",
    "password": "wrongpassword"
  }'
```

---

## 👤 Patient Management Endpoints

### 5. Get Patient Details
```bash
# Replace PATIENT_ID with actual ID from login
curl -X GET "http://localhost:8000/api/patients/507f1f77bcf86cd799439011"
```

---

### 6. List All Patients (Paginated)
```bash
curl -X GET "http://localhost:8000/api/patients/?skip=0&limit=10&active_only=true"
```

---

### 7. Update Patient Profile
```bash
curl -X PUT "http://localhost:8000/api/patients/update/507f1f77bcf86cd799439011" \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "+9876543210",
    "address": "456 Oak Avenue, Los Angeles, CA 90001",
    "medical_history": "Asthma, managed with inhaler"
  }'
```

---

### 8. Update All Patient Fields
```bash
curl -X PUT "http://localhost:8000/api/patients/update/507f1f77bcf86cd799439011" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Jonathan",
    "last_name": "Williams",
    "email": "jonathan.williams@example.com",
    "phone": "+1122334455",
    "date_of_birth": "1990-06-20",
    "gender": "Male",
    "address": "789 Pine Street, Chicago, IL 60601",
    "emergency_contact": "+1555666777",
    "medical_history": "Diabetes Type 2"
  }'
```

---

### 9. Change Password
```bash
curl -X POST "http://localhost:8000/api/patients/change-password/507f1f77bcf86cd799439011" \
  -H "Content-Type: application/json" \
  -d '{
    "old_password": "password123",
    "new_password": "newpassword456",
    "confirm_password": "newpassword456"
  }'
```

---

### 10. Delete Patient (Soft Delete)
```bash
curl -X DELETE "http://localhost:8000/api/patients/softDelete/507f1f77bcf86cd799439011"
```

**Expected Response:** 204 No Content

---

## 📊 Dashboard & Analytics Endpoints

### 11. Get Patient Dashboard
```bash
curl -X GET "http://localhost:8000/api/patients/dashboard/507f1f77bcf86cd799439011"
```

**Response includes:**
- Next appointment
- Session counts
- Statistics
- Member since date

---

### 12. Get Patient Sessions
```bash
curl -X GET "http://localhost:8000/api/patients/sessions/507f1f77bcf86cd799439011"
```

**Response includes:**
- Upcoming sessions
- Past sessions
- Emotion summaries
- Doctor information

---

### 13. Get Patient Statistics
```bash
curl -X GET "http://localhost:8000/api/patients/stats/507f1f77bcf86cd799439011"
```

**Response includes:**
- Total sessions
- Completed sessions
- Pending sessions
- Assigned doctors count
- Total emotions detected

---

## 🔍 Profile & Search Endpoints

### 14. Get Complete Patient Profile (⭐ RECOMMENDED)
```bash
curl -X GET "http://localhost:8000/api/patients/profile/507f1f77bcf86cd799439011"
```

**Returns in single request:**
- Patient information
- Upcoming sessions
- Past sessions
- Assigned doctors
- Account statistics

**This is the best endpoint for complete data!**

---

### 15. Search Patients by Name
```bash
curl -X GET "http://localhost:8000/api/patients/search/?query=john&limit=20"
```

---

### 16. Search Patients by Email
```bash
curl -X GET "http://localhost:8000/api/patients/search/?query=example.com&limit=50"
```

---

### 17. Get Total Patient Count
```bash
curl -X GET "http://localhost:8000/api/patients/stats/count"
```

**Response:**
```json
{
  "total_patients": 42
}
```

---

## 🧪 Error Testing Commands

### Test: Duplicate Email
```bash
curl -X POST "http://localhost:8000/api/patients/register" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Duplicate",
    "last_name": "Email",
    "email": "john.doe@example.com",
    "password": "password123",
    "confirm_password": "password123"
  }'
```

**Expected Error:** 400 - Patient with this email already exists

---

### Test: Password Mismatch
```bash
curl -X POST "http://localhost:8000/api/patients/register" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Test",
    "last_name": "User",
    "email": "test@example.com",
    "password": "password123",
    "confirm_password": "differentpassword"
  }'
```

**Expected Error:** 400 - Passwords do not match

---

### Test: Invalid Patient ID
```bash
curl -X GET "http://localhost:8000/api/patients/invalid_id"
```

**Expected Error:** 400 - Invalid ObjectId format

---

### Test: Non-existent Patient
```bash
curl -X GET "http://localhost:8000/api/patients/507f1f77bcf86cd799439999"
```

**Expected Error:** 404 - Patient not found

---

## 🔧 Advanced cURL Usage

### Save Response to File
```bash
curl -X POST "http://localhost:8000/api/patients/register" \
  -H "Content-Type: application/json" \
  -d '{...}' > response.json
```

---

### Pretty Print JSON (using jq)
```bash
curl -s -X GET "http://localhost:8000/api/patients/507f1f77bcf86cd799439011" | jq .
```

**Install jq:**
```bash
# Windows (with Chocolatey)
choco install jq

# Linux/Mac (Homebrew)
brew install jq
```

---

### Extract Specific Field from Response
```bash
curl -s -X POST "http://localhost:8000/api/patients/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "john.doe@example.com", "password": "password123"}' \
  | jq '.patient_id'
```

---

### Save Patient ID to Variable
```bash
PATIENT_ID=$(curl -s -X POST "http://localhost:8000/api/patients/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "john.doe@example.com", "password": "password123"}' \
  | jq -r '.patient_id')

echo "Patient ID: $PATIENT_ID"

# Use in next request
curl -X GET "http://localhost:8000/api/patients/$PATIENT_ID"
```

---

### Test with Custom Headers
```bash
curl -X GET "http://localhost:8000/api/patients/507f1f77bcf86cd799439011" \
  -H "Content-Type: application/json" \
  -H "User-Agent: MyApp/1.0" \
  -H "X-Custom-Header: CustomValue"
```

---

## 📝 Bash Script for Complete Testing

```bash
#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

BASE_URL="http://localhost:8000/api/patients"

echo "====== Patient API Testing ======"

# 1. Register Patient
echo -e "\n${GREEN}1. Registering patient...${NC}"
REGISTER_RESPONSE=$(curl -s -X POST "$BASE_URL/register" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "John",
    "last_name": "Doe",
    "email": "john.doe@example.com",
    "password": "password123",
    "confirm_password": "password123",
    "phone": "+1234567890"
  }')

PATIENT_ID=$(echo $REGISTER_RESPONSE | jq -r '.patient_id')
echo "Patient ID: $PATIENT_ID"

# 2. Login Patient
echo -e "\n${GREEN}2. Logging in...${NC}"
LOGIN_RESPONSE=$(curl -s -X POST "$BASE_URL/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john.doe@example.com",
    "password": "password123"
  }')

echo $LOGIN_RESPONSE | jq .

# 3. Get Profile
echo -e "\n${GREEN}3. Getting patient profile...${NC}"
curl -s -X GET "$BASE_URL/profile/$PATIENT_ID" | jq .

# 4. Update Profile
echo -e "\n${GREEN}4. Updating profile...${NC}"
curl -s -X PUT "$BASE_URL/update/$PATIENT_ID" \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "+9876543210",
    "address": "456 Oak Avenue, LA"
  }' | jq .

# 5. Get Dashboard
echo -e "\n${GREEN}5. Getting dashboard...${NC}"
curl -s -X GET "$BASE_URL/dashboard/$PATIENT_ID" | jq .

# 6. Get Sessions
echo -e "\n${GREEN}6. Getting sessions...${NC}"
curl -s -X GET "$BASE_URL/sessions/$PATIENT_ID" | jq .

# 7. Get Stats
echo -e "\n${GREEN}7. Getting statistics...${NC}"
curl -s -X GET "$BASE_URL/stats/$PATIENT_ID" | jq .

# 8. Search Patients
echo -e "\n${GREEN}8. Searching patients...${NC}"
curl -s -X GET "$BASE_URL/search/?query=john&limit=10" | jq .

# 9. List All Patients
echo -e "\n${GREEN}9. Listing all patients...${NC}"
curl -s -X GET "$BASE_URL/?skip=0&limit=5" | jq .

# 10. Get Total Count
echo -e "\n${GREEN}10. Getting total patient count...${NC}"
curl -s -X GET "$BASE_URL/stats/count" | jq .

echo -e "\n${GREEN}====== Testing Complete ======${NC}"
```

**Save as `test_patient_api.sh` and run:**
```bash
chmod +x test_patient_api.sh
./test_patient_api.sh
```

---

## 🐍 Python Script for Testing

```python
import requests
import json

BASE_URL = "http://localhost:8000/api/patients"

def register_patient(first_name, last_name, email, password):
    """Register a new patient"""
    data = {
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
        "password": password,
        "confirm_password": password,
        "phone": "+1234567890"
    }
    response = requests.post(f"{BASE_URL}/register", json=data)
    return response.json()

def login_patient(email, password):
    """Login patient"""
    data = {
        "email": email,
        "password": password
    }
    response = requests.post(f"{BASE_URL}/login", json=data)
    return response.json()

def get_profile(patient_id):
    """Get patient profile"""
    response = requests.get(f"{BASE_URL}/profile/{patient_id}")
    return response.json()

def update_profile(patient_id, **kwargs):
    """Update patient profile"""
    response = requests.put(f"{BASE_URL}/update/{patient_id}", json=kwargs)
    return response.json()

def get_dashboard(patient_id):
    """Get patient dashboard"""
    response = requests.get(f"{BASE_URL}/dashboard/{patient_id}")
    return response.json()

# Test execution
if __name__ == "__main__":
    print("1. Registering patient...")
    reg = register_patient("John", "Doe", "john.doe@example.com", "password123")
    print(json.dumps(reg, indent=2))
    
    patient_id = reg.get("patient_id")
    
    print("\n2. Logging in...")
    login = login_patient("john.doe@example.com", "password123")
    print(json.dumps(login, indent=2))
    
    print("\n3. Getting profile...")
    profile = get_profile(patient_id)
    print(json.dumps(profile, indent=2))
    
    print("\n4. Updating profile...")
    update = update_profile(patient_id, phone="+9876543210", address="456 Oak Ave")
    print(json.dumps(update, indent=2))
    
    print("\n5. Getting dashboard...")
    dashboard = get_dashboard(patient_id)
    print(json.dumps(dashboard, indent=2))
```

---

## 🎯 Common cURL Patterns

### POST Request Template
```bash
curl -X POST "http://localhost:8000/api/endpoint" \
  -H "Content-Type: application/json" \
  -d '{"key": "value"}'
```

### GET Request Template
```bash
curl -X GET "http://localhost:8000/api/endpoint/id"
```

### PUT Request Template
```bash
curl -X PUT "http://localhost:8000/api/endpoint/id" \
  -H "Content-Type: application/json" \
  -d '{"key": "new_value"}'
```

### DELETE Request Template
```bash
curl -X DELETE "http://localhost:8000/api/endpoint/id"
```

---

## 🔗 Quick Copy-Paste Commands

### Quick Test Sequence
```bash
# 1. Register
curl -X POST "http://localhost:8000/api/patients/register" -H "Content-Type: application/json" -d '{"first_name":"John","last_name":"Doe","email":"john@example.com","password":"pass123","confirm_password":"pass123"}'

# 2. Login
curl -X POST "http://localhost:8000/api/patients/login" -H "Content-Type: application/json" -d '{"email":"john@example.com","password":"pass123"}'

# 3. Get Profile (replace ID)
curl -X GET "http://localhost:8000/api/patients/profile/ID_HERE"
```

---

Ready to test via cURL! 🚀

All endpoints are ready for CLI testing.
