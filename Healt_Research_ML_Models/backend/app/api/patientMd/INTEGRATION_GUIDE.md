# Patient API Integration Guide

## Project Structure

```
backend/app/
├── api/
│   ├── emotion_api.py          # Main FastAPI app
│   ├── patient_routes.py       # NEW: Patient management
│   ├── doctor_routes.py        # Doctor management
│   ├── session_routes.py       # Session management
│   ├── PATIENT_API_DOCUMENTATION.md
│   └── PATIENT_API_EXAMPLES.md
├── database/
│   └── mongodb.py              # MongoDB connection
├── models/
│   └── emotion_system.py       # Emotion detection model
└── ...
```

## API Endpoints Organization

### Base URL
```
http://localhost:8000
```

### Patient Routes (`/api/patients`)
- **Authentication**: Register, Login, Password Management
- **Profile Management**: CRUD operations for patient data
- **Dashboard**: Session tracking, statistics, emotion history
- **Search**: Find patients by name or email

### Doctor Routes (`/api/doctors`)
- **Authentication**: Register, Login
- **Patient Management**: Link patients to doctors
- **Dashboard**: View assigned patients and sessions
- **Session Monitoring**: Real-time emotion predictions

### Session Routes (`/api/sessions`)
- **Session Management**: Create, update, delete sessions
- **Session Analytics**: Emotion analysis, session statistics
- **Doctor Availability**: Check available doctors for scheduling

### Emotion Detection (`/api, /predict, etc.`)
- **Image Prediction**: Single image emotion detection
- **Batch Prediction**: Multiple images at once
- **Video Processing**: Analyze emotions in video files
- **Real-time Analysis**: Process webcam or live streams

---

## Database Collections Structure

### Patients Collection
```javascript
{
  "_id": ObjectId,
  "first_name": String,
  "last_name": String,
  "email": String,
  "password": String,
  "phone": String,
  "date_of_birth": String,
  "gender": String,
  "address": String,
  "emergency_contact": String,
  "medical_history": String,
  "assigned_doctors": [ObjectId],  // References to doctor IDs
  "created_at": ISODate,
  "updated_at": ISODate,
  "is_active": Boolean
}
```

### Doctors Collection
```javascript
{
  "_id": ObjectId,
  "full_name": String,
  "email": String,
  "specialization": String,
  "license_number": String,
  "phone": String,
  "clinic_address": String,
  "experience_years": Number,
  "password": String,
  "created_at": ISODate,
  "updated_at": ISODate,
  "is_active": Boolean
}
```

### Sessions Collection
```javascript
{
  "_id": ObjectId,
  "session_id": String,
  "user_id": String,           // References patient
  "doctor_id": String,         // References doctor
  "session_date": ISODate,
  "duration_minutes": Number,
  "status": String,            // pending, completed, cancelled
  "frames": [Object],          // Uploaded frame metadata
  "predictions": [
    {
      "emotion": String,
      "confidence": Number,
      "timestamp": ISODate
    }
  ],
  "completion_notes": String,
  "completed_at": ISODate,
  "created_at": ISODate,
  "updated_at": ISODate
}
```

---

## Common Integration Workflows

### 1. Patient Registration & Onboarding

```
Frontend Flow:
┌─────────────────────────────────────────┐
│ 1. Patient Registration Page            │
│    - Display registration form          │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│ POST /api/patients/register             │
│ - Create patient account                │
│ - Store patient_id from response        │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│ 2. Login Page                           │
│    - Patient enters credentials         │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│ POST /api/patients/login                │
│ - Authenticate patient                  │
│ - Get patient_id and doctor info        │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│ 3. Dashboard (after login)              │
│    - GET /api/patients/dashboard/{id}   │
│    - Display next appointment           │
│    - Show session statistics            │
└─────────────────────────────────────────┘
```

### 2. Patient Session & Emotion Detection Flow

```
┌────────────────────────────────────────────────┐
│ Patient Starts Therapeutic Session             │
└──────────────────┬───────────────────────────-──┘
                   │
                   ▼
┌────────────────────────────────────────────────┐
│ Emotion Detection Runs (via Webcam/Video)      │
│ - POST /predict (for each frame)               │
│ - POST /predict/batch (multiple images)        │
│ - POST /video/process (for video analysis)     │
└──────────────────┬───────────────────────────-──┘
                   │
                   ▼
┌────────────────────────────────────────────────┐
│ Save Results to Session                        │
│ - Store predictions in Session.predictions[]   │
│ - Update emotion_summary                       │
└──────────────────┬───────────────────────────-──┘
                   │
                   ▼
┌────────────────────────────────────────────────┐
│ Update Session Status                          │
│ - POST /api/sessions/{id}/complete-status      │
│ - Mark as "completed"                          │
└────────────────────────────────────────────────┘
```

### 3. Doctor Views Patient Progress

```
Doctor Login:
┌──────────────────────────────────────────┐
│ POST /api/doctors/login                  │
│ - Authenticate doctor                    │
│ - Get doctor_id                          │
└────────────┬─────────────────────────────┘
             │
             ▼
Doctor Dashboard:
┌──────────────────────────────────────────┐
│ GET /api/doctors/sessions/{doctor_id}    │
│ - Load all patient sessions              │
│ - See next appointments                  │
└────────────┬─────────────────────────────┘
             │
             ▼
Patient Details & History:
┌──────────────────────────────────────────┐
│ GET /api/patients/profile/{patient_id}   │
│ - View complete patient profile          │
│ - See all past sessions with emotions    │
│ - View emotional patterns                │
└──────────────────────────────────────────┘
             │
             ▼
Real-time Monitoring:
┌──────────────────────────────────────────┐
│ GET /api/doctors/realtime-predictions/   │
│ - Monitor active session emotions        │
│ - Real-time emotion detection results    │
└──────────────────────────────────────────┘
```

### 4. Patient Views Their History

```
┌──────────────────────────────┐
│ GET /api/patients/{id}       │
│ View current profile         │
└────────┬─────────────────────┘
         │
         ▼
┌──────────────────────────────┐
│ GET /api/patients/sessions/  │
│ View all past/upcoming       │
│ sessions & emotion summaries  │
└────────┬─────────────────────┘
         │
         ▼
┌──────────────────────────────┐
│ GET /api/patients/stats/     │
│ View overall statistics      │
│ - Total emotions detected    │
│ - Total sessions completed   │
│ - Doctor assignments         │
└──────────────────────────────┘
```

---

## Frontend Implementation Examples

### React/Vue Component Integration

```javascript
// Example: Patient Dashboard Component

import axios from 'axios';

const PatientDashboard = ({ patientId }) => {
  const [dashboard, setDashboard] = useState(null);
  const [sessions, setSessions] = useState([]);
  const [stats, setStats] = useState(null);

  useEffect(() => {
    // Fetch all dashboard data
    const fetchDashboard = async () => {
      try {
        // Get dashboard overview
        const dashResponse = await axios.get(
          `/api/patients/dashboard/${patientId}`
        );
        setDashboard(dashResponse.data);

        // Get detailed sessions
        const sessResponse = await axios.get(
          `/api/patients/sessions/${patientId}`
        );
        setSessions(sessResponse.data.sessions);

        // Get statistics
        const statsResponse = await axios.get(
          `/api/patients/stats/${patientId}`
        );
        setStats(statsResponse.data);
      } catch (error) {
        console.error('Error fetching dashboard:', error);
      }
    };

    fetchDashboard();
  }, [patientId]);

  return (
    <div className="dashboard">
      {dashboard && (
        <>
          <h1>Welcome, {dashboard.full_name}</h1>
          
          {/* Next Appointment */}
          {dashboard.next_appointment && (
            <div className="next-appointment">
              <h3>Next Appointment</h3>
              <p>Doctor: {dashboard.next_appointment.doctor_name}</p>
              <p>Date: {dashboard.next_appointment.session_date}</p>
            </div>
          )}

          {/* Quick Stats */}
          <div className="stats">
            <p>Sessions: {stats?.total_sessions}</p>
            <p>Completed: {stats?.completed_sessions}</p>
            <p>Emotions Detected: {stats?.total_emotions_detected}</p>
          </div>

          {/* Sessions List */}
          <div className="sessions">
            {sessions.map(session => (
              <div key={session.session_id} className="session-card">
                <h4>{session.doctor_name}</h4>
                <p>Status: {session.session_status}</p>
                <p>Date: {session.session_date}</p>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
};
```

### Profile Update Component

```javascript
const PatientProfileUpdate = ({ patientId }) => {
  const [formData, setFormData] = useState({
    phone: '',
    address: '',
    medical_history: ''
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const response = await axios.put(
        `/api/patients/update/${patientId}`,
        formData
      );
      alert('Profile updated successfully');
      setFormData(response.data);
    } catch (error) {
      alert('Error updating profile: ' + error.response.data.error);
    }
  };

  return (
    <form onSubmit={handleSubmit}>
      <input
        name="phone"
        value={formData.phone}
        onChange={(e) => setFormData({...formData, phone: e.target.value})}
        placeholder="Phone"
      />
      <input
        name="address"
        value={formData.address}
        onChange={(e) => setFormData({...formData, address: e.target.value})}
        placeholder="Address"
      />
      <textarea
        name="medical_history"
        value={formData.medical_history}
        onChange={(e) => setFormData({...formData, medical_history: e.target.value})}
        placeholder="Medical History"
      />
      <button type="submit">Update Profile</button>
    </form>
  );
};
```

---

## Running the API

### Prerequisites
```bash
pip install fastapi uvicorn motor pymongo python-multipart opencv-python pillow
```

### Start the Server
```bash
cd backend/app/api
uvicorn emotion_api:app --reload --host 0.0.0.0 --port 8000
```

### API Documentation
Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## Important Notes

### Security Considerations
- **TODO**: Implement bcrypt for password hashing
- Implement JWT tokens for authentication instead of plain email/password
- Add CORS configuration for specific domains
- Validate all inputs on server side
- Implement rate limiting for sensitive endpoints

### Database Considerations
- Create indexes on frequently queried fields:
  - `patients.email`
  - `patients.created_at`
  - `sessions.user_id`
  - `sessions.doctor_id`

### Performance
- Pagination is implemented for listing endpoints
- Use `.to_list(length=limit)` to avoid memory issues with large datasets
- Consider caching for frequently accessed data (dashboard, stats)

### Error Handling
All endpoints follow consistent error response format:
```json
{
  "error": "Error description",
  "status_code": HTTP_CODE,
  "timestamp": "ISO8601_TIMESTAMP"
}
```

---

## Next Steps

1. **Implement Authentication**: Add JWT tokens and refresh tokens
2. **Add Testing**: Create unit and integration tests
3. **Password Hashing**: Use bcrypt or argon2 for password security
4. **Logging**: Add comprehensive logging for debugging
5. **Monitoring**: Set up health checks and monitoring
6. **API Versioning**: Plan for API v2 with breaking changes
7. **Documentation**: Keep docs in sync with code (consider OpenAPI/Swagger)
