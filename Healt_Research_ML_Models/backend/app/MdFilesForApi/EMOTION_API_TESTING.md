# 🎭 Emotion Detection API Testing Guide

## 📌 Base URL
```
http://localhost:8000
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

## 📊 Supported Emotions
- **Anger** - Angry, irritated, or frustrated expression
- **Confused** - Puzzled or uncertain expression
- **Excited** - Enthusiastic or energetic expression
- **Fear** - Scared or anxious expression
- **Happy** - Joyful or pleased expression
- **Sadness** - Sad or sorrowful expression
- **Surprised** - Shocked or amazed expression
- **Thoughtful** - Contemplative or pensive expression

---

## 🔍 1. HEALTH CHECK & MODEL INFO

### 1.1 Health Check
**Endpoint:** `GET /health`

**Purpose:** Verify API is running and check model status

**Request:**
```bash
curl -X GET "http://localhost:8000/api/emotion/health"
```

**Response (Success - 200):**
```json
{
  "status": "healthy",
  "is_model_loaded": true,
  "model_file_path": "D:\\PROJECTS\\HealthResearch\\Healt_Research_ML_Models\\backend\\app\\models\\best_new_emotion_model.pt",
  "device": "cuda",
  "timestamp": "2026-03-01T10:30:45.123456"
}
```

**Response (Model Not Loaded):**
```json
{
  "status": "model_not_loaded",
  "is_model_loaded": false,
  "model_file_path": "D:\\PROJECTS\\HealthResearch\\Healt_Research_ML_Models\\backend\\app\\models\\best_new_emotion_model.pt",
  "device": "N/A",
  "timestamp": "2026-03-01T10:30:45.123456"
}
```

---

### 1.2 Get Model Information
**Endpoint:** `GET /model/info`

**Purpose:** Get detailed information about the loaded model

**Request:**
```bash
curl -X GET "http://localhost:8000/model/info"
```

**Response (Success - 200):**
```json
{
  "model_name": "EfficientNet-B0",
  "num_classes": 8,
  "emotion_classes": [
    "Anger", "Confused", "Excited", "Fear",
    "Happy", "Sadness", "Surprised", "Thoughtful"
  ],
  "input_size": 224,
  "model_size_mb": 55.39,
  "training_framework": "PyTorch",
  "device": "cuda"
}
```

---

### 1.3 List Supported Emotions
**Endpoint:** `GET /emotions/list`

**Purpose:** Get list of all supported emotions with descriptions

**Request:**
```bash
curl -X GET "http://localhost:8000/api/emotion/emotions/list"
```

**Response (Success - 200):**
```json
{
  "emotions": [
    "Anger", "Confused", "Excited", "Fear",
    "Happy", "Sadness", "Surprised", "Thoughtful"
  ],
  "count": 8,
  "descriptions": {
    "Anger": "Angry, irritated, or frustrated expression",
    "Confused": "Puzzled or uncertain expression",
    "Excited": "Enthusiastic or energetic expression",
    "Fear": "Scared or anxious expression",
    "Happy": "Joyful or pleased expression",
    "Sadness": "Sad or sorrowful expression",
    "Surprised": "Shocked or amazed expression",
    "Thoughtful": "Contemplative or pensive expression"
  }
}
```

---

## 🖼️ 2. SINGLE IMAGE PREDICTION

### 2.1 Predict from File Upload
**Endpoint:** `POST /predict`

**Purpose:** Upload an image and get emotion prediction

**Request:**
```bash
curl -X POST "http://localhost:8000/predict" \
  -F "file=@path/to/image.jpg" \
  -F "detect_face=true"
```

**Parameters:**
- `file` (multipart/form-data) - Image file (jpg, jpeg, png)
- `detect_face` (boolean, optional) - Whether to detect and crop face first (default: true)

**Response (Success - 200):**
```json
{
  "emotion": "Happy",
  "confidence": 0.9245,
  "probabilities": {
    "Anger": 0.0123,
    "Confused": 0.0087,
    "Excited": 0.0234,
    "Fear": 0.0012,
    "Happy": 0.9245,
    "Sadness": 0.0156,
    "Surprised": 0.0089,
    "Thoughtful": 0.0054
  },
  "face_detected": true,
  "timestamp": "2026-03-01T10:35:20.456789"
}
```

**Response (Error - No Face Detected):**
```json
{
  "emotion": "Neutral",
  "confidence": 0.0,
  "probabilities": {},
  "face_detected": false,
  "timestamp": "2026-03-01T10:35:20.456789"
}
```

---

### 2.2 Predict from Base64 Image
**Endpoint:** `POST /predict/base64`

**Purpose:** Send base64 encoded image for emotion detection

**Request:**
```bash
curl -X POST "http://localhost:8000/predict/base64" \
  -H "Content-Type: application/json" \
  -d '{
    "image": "data:image/jpeg;base64,/9j/4AAQSkZJRgABAQEAYABgAAD/2wBDAAEBAQEBAQEBAQEBAQEBA...",
    "detect_face": true
  }'
```

**Parameters:**
- `image` (string) - Base64 encoded image (with or without data URI prefix)
- `detect_face` (boolean, optional) - Whether to detect face first (default: true)

**Response (Success - 200):**
```json
{
  "emotion": "Excited",
  "confidence": 0.8765,
  "probabilities": {
    "Anger": 0.0145,
    "Confused": 0.0098,
    "Excited": 0.8765,
    "Fear": 0.0023,
    "Happy": 0.0654,
    "Sadness": 0.0187,
    "Surprised": 0.0089,
    "Thoughtful": 0.0039
  },
  "face_detected": true,
  "timestamp": "2026-03-01T10:40:15.789012"
}
```

---

### 2.3 Predict from Image URL
**Endpoint:** `POST /predict/url`

**Purpose:** Provide image URL for emotion detection

**Request:**
```bash
curl -X POST "http://localhost:8000/predict/url" \
  -H "Content-Type: application/json" \
  -d '{
    "image_url": "https://example.com/image.jpg",
    "detect_face": true
  }'
```

**Parameters:**
- `image_url` (string) - URL of the image
- `detect_face` (boolean, optional) - Whether to detect face first (default: true)

**Response (Success - 200):**
```json
{
  "emotion": "Sad",
  "confidence": 0.7823,
  "probabilities": {
    "Anger": 0.0234,
    "Confused": 0.0345,
    "Excited": 0.0092,
    "Fear": 0.0456,
    "Happy": 0.0234,
    "Sadness": 0.7823,
    "Surprised": 0.0567,
    "Thoughtful": 0.0249
  },
  "face_detected": true,
  "timestamp": "2026-03-01T10:45:30.234567"
}
```

---

## 📦 3. BATCH PREDICTIONS

### 3.1 Batch Predict from Multiple Images
**Endpoint:** `POST /predict/batch`

**Purpose:** Predict emotions for multiple images at once

**Request:**
```bash
curl -X POST "http://localhost:8000/predict/batch" \
  -H "Content-Type: application/json" \
  -d '{
    "images": [
      "data:image/jpeg;base64,/9j/4AAQSkZJ...",
      "data:image/jpeg;base64,/9j/4AAQSkZJ...",
      "data:image/jpeg;base64,/9j/4AAQSkZJ..."
    ],
    "detect_face": true
  }'
```

**Parameters:**
- `images` (array) - List of base64 encoded images
- `detect_face` (boolean, optional) - Whether to detect faces (default: true)
- **Max 50 images per batch**

**Response (Success - 200):**
```json
{
  "total": 3,
  "predictions": [
    {
      "emotion": "Happy",
      "confidence": 0.9245,
      "probabilities": {
        "Anger": 0.0123,
        "Confused": 0.0087,
        "Excited": 0.0234,
        "Fear": 0.0012,
        "Happy": 0.9245,
        "Sadness": 0.0156,
        "Surprised": 0.0089,
        "Thoughtful": 0.0054
      },
      "face_detected": true,
      "timestamp": "2026-03-01T10:50:10.123456"
    },
    {
      "emotion": "Excited",
      "confidence": 0.8765,
      "probabilities": {
        "Anger": 0.0145,
        "Confused": 0.0098,
        "Excited": 0.8765,
        "Fear": 0.0023,
        "Happy": 0.0654,
        "Sadness": 0.0187,
        "Surprised": 0.0089,
        "Thoughtful": 0.0039
      },
      "face_detected": true,
      "timestamp": "2026-03-01T10:50:11.234567"
    },
    {
      "emotion": "Sad",
      "confidence": 0.7823,
      "probabilities": {
        "Anger": 0.0234,
        "Confused": 0.0345,
        "Excited": 0.0092,
        "Fear": 0.0456,
        "Happy": 0.0234,
        "Sadness": 0.7823,
        "Surprised": 0.0567,
        "Thoughtful": 0.0249
      },
      "face_detected": true,
      "timestamp": "2026-03-01T10:50:12.345678"
    }
  ]
}
```

---

## 🎥 4. VIDEO PROCESSING

### 4.1 Process Video File
**Endpoint:** `POST /video/process`

**Purpose:** Process video and detect emotions frame by frame

**Request:**
```bash
curl -X POST "http://localhost:8000/video/process" \
  -F "file=@path/to/video.mp4" \
  -F "save_output=true"
```

**Parameters:**
- `file` (multipart/form-data) - Video file (mp4, avi, mov, etc.)
- `save_output` (boolean, optional) - Whether to save annotated video (default: false)

**Response (Success - 200):**
```json
{
  "total_frames": 150,
  "analysis": {
    "Happy": 45,
    "Excited": 30,
    "Neutral": 35,
    "Sad": 20,
    "Confused": 15,
    "Surprised": 5
  },
  "emotional_score": 0.7234,
  "has_output_video": true,
  "frame_sample": [
    {
      "frame": 0,
      "emotion": "Happy",
      "confidence": 0.9245,
      "timestamp": "2026-03-01T10:55:00.000000"
    },
    {
      "frame": 1,
      "emotion": "Happy",
      "confidence": 0.8965,
      "timestamp": "2026-03-01T10:55:00.033333"
    }
  ]
}
```

---

## 📈 5. ANALYSIS ENDPOINTS

### 5.1 Analyze Emotion Distribution
**Endpoint:** `POST /analyze/results`

**Purpose:** Analyze a collection of emotion detection results

**Request:**
```bash
curl -X POST "http://localhost:8000/analyze/results" \
  -H "Content-Type: application/json" \
  -d '{
    "results": [
      {
        "emotion": "Happy",
        "confidence": 0.9245,
        "timestamp": "2026-03-01T10:00:00Z"
      },
      {
        "emotion": "Excited",
        "confidence": 0.8765,
        "timestamp": "2026-03-01T10:00:05Z"
      },
      {
        "emotion": "Sad",
        "confidence": 0.7823,
        "timestamp": "2026-03-01T10:00:10Z"
      }
    ]
  }'
```

**Response (Success - 200):**
```json
{
  "analysis": {
    "Happy": 1,
    "Excited": 1,
    "Sad": 1
  },
  "emotional_score": 0.8611
}
```

---

## 🐛 ERROR HANDLING

### Common Error Responses

**503 - Model Not Loaded:**
```json
{
  "error": "Model not loaded",
  "status_code": 503,
  "timestamp": "2026-03-01T10:60:00.000000"
}
```

**400 - Invalid Image Format:**
```json
{
  "error": "File must be an image",
  "status_code": 400,
  "timestamp": "2026-03-01T10:61:00.000000"
}
```

**400 - Batch Size Exceeded:**
```json
{
  "error": "Maximum 50 images per batch",
  "status_code": 400,
  "timestamp": "2026-03-01T10:62:00.000000"
}
```

**400 - Invalid Base64:**
```json
{
  "error": "Invalid base64 image: [error details]",
  "status_code": 400,
  "timestamp": "2026-03-01T10:63:00.000000"
}
```

**400 - URL Download Failed:**
```json
{
  "error": "Failed to download image: [error details]",
  "status_code": 400,
  "timestamp": "2026-03-01T10:64:00.000000"
}
```

**500 - Server Error:**
```json
{
  "error": "Internal server error",
  "detail": "[error details]",
  "status_code": 500,
  "timestamp": "2026-03-01T10:65:00.000000"
}
```

---

## 📝 TESTING CHECKLIST

- [ ] Server starts successfully
- [ ] Health check endpoint returns model loaded
- [ ] Model info endpoint provides correct details
- [ ] Emotions list endpoint works
- [ ] Single image prediction works
- [ ] Base64 image prediction works
- [ ] URL image prediction works
- [ ] Batch predictions work (up to 50 images)
- [ ] Video processing works
- [ ] Analysis endpoint works
- [ ] Error handling works correctly

---

## 🔗 Related Documentation
- [TESTING_APIS_COMPLETE.md](./TESTING_APIS_COMPLETE.md) - Patient API Testing
- [SESSION_ROUTES_TESTING.md](./SESSION_ROUTES_TESTING.md) - Session Management API
- [API Documentation](./docs) - Full API Documentation
