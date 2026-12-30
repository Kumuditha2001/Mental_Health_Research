# Emotion Detection Backend - README

## Overview
This is a complete backend system for emotion detection using EfficientNet-B0 trained on Indian facial expressions.

## Features
- **8 Emotion Classes**: Anger, Confused, Excited, Fear, Happy, Sadness, Surprised, Thaughtful
- **EfficientNet-B0 Architecture**: Lightweight and accurate
- **Face Detection**: Automatic face detection using MediaPipe or OpenCV
- **RESTful API**: FastAPI-based endpoints for easy integration
- **Real-time Processing**: Webcam and video support
- **Batch Processing**: Multiple image prediction

## Project Structure
```
backend/
├── app/
│   ├── api/
│   │   ├── __init__.py
│   │   └── emotion_api.py          # FastAPI endpoints
│   ├── models/
│   │   ├── emotion_system.py       # Core detection system
│   │   ├── best_new_emotion_model.pt   # Trained model
│   │   └── train_new_emotion_model.ipynb  # Training notebook
│   └── data/                       # Training data
├── requirements.txt
└── README.md
```

## Installation

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Verify Model
Ensure `best_new_emotion_model.pt` exists in the `app/models/` directory.

## Usage

### Python API (Direct Usage)

#### Single Image Prediction
```python
from models.emotion_system import EmotionDetector

# Initialize detector
detector = EmotionDetector(model_path='models/best_new_emotion_model.pt')

# Predict from image file
result = detector.predict('path/to/image.jpg', detect_face=True)
print(f"Emotion: {result['emotion']}")
print(f"Confidence: {result['confidence']:.2f}")
print(f"Probabilities: {result['probabilities']}")
```

#### Batch Prediction
```python
# Predict multiple images
images = ['image1.jpg', 'image2.jpg', 'image3.jpg']
results = detector.predict_batch(images, detect_face=True)

for i, result in enumerate(results):
    print(f"Image {i+1}: {result['emotion']} ({result['confidence']:.2f})")
```

#### Webcam Detection
```python
# Run real-time webcam detection
detector.run_webcam(show_probabilities=True, save_results=True)
```

#### Video Processing
```python
from models.emotion_system import process_video_file

# Process video file
results = process_video_file(
    detector, 
    'input_video.mp4', 
    output_path='output_annotated.mp4',
    save_json=True
)
```

#### Base64 Image
```python
# Predict from base64 encoded image
import base64

with open('image.jpg', 'rb') as f:
    img_base64 = base64.b64encode(f.read()).decode()

result = detector.predict_from_base64(img_base64, detect_face=True)
```

### REST API (FastAPI)

#### Start the API Server
```bash
# Development mode
cd app
python -m uvicorn api.emotion_api:app --reload --host 0.0.0.0 --port 8000

# Production mode
uvicorn api.emotion_api:app --host 0.0.0.0 --port 8000 --workers 4
```

#### API Endpoints

##### 1. Health Check
```bash
curl http://localhost:8000/health
```

##### 2. Get Model Info
```bash
curl http://localhost:8000/model/info
```

##### 3. Predict from Image File
```bash
curl -X POST "http://localhost:8000/predict" \
  -F "file=@image.jpg" \
  -F "detect_face=true"
```

##### 4. Predict from Base64
```bash
curl -X POST "http://localhost:8000/predict/base64" \
  -H "Content-Type: application/json" \
  -d '{
    "image": "base64_encoded_image_string",
    "detect_face": true
  }'
```

##### 5. Batch Prediction
```bash
curl -X POST "http://localhost:8000/predict/batch" \
  -H "Content-Type: application/json" \
  -d '{
    "images": ["base64_1", "base64_2"],
    "detect_face": true
  }'
```

##### 6. Predict from URL
```bash
curl -X POST "http://localhost:8000/predict/url?image_url=https://example.com/image.jpg&detect_face=true"
```

##### 7. Process Video
```bash
curl -X POST "http://localhost:8000/video/process" \
  -F "file=@video.mp4" \
  -F "save_output=true"
```

##### 8. List Emotions
```bash
curl http://localhost:8000/emotions/list
```

#### API Documentation
Interactive API docs available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Command Line Interface

```bash
# Get model info
python models/emotion_system.py --mode info --model best_new_emotion_model.pt

# Predict single image
python models/emotion_system.py --mode predict --model best_new_emotion_model.pt --image test.jpg

# Run webcam
python models/emotion_system.py --mode webcam --model best_new_emotion_model.pt

# Process video
python models/emotion_system.py --mode video --model best_new_emotion_model.pt --video input.mp4 --output output.mp4
```

## API Response Format

### Prediction Response
```json
{
  "emotion": "Happy",
  "confidence": 0.92,
  "probabilities": {
    "Anger": 0.01,
    "Confused": 0.02,
    "Excited": 0.03,
    "Fear": 0.00,
    "Happy": 0.92,
    "Sadness": 0.01,
    "Surprised": 0.01,
    "Thaughtful": 0.00
  },
  "face_detected": true,
  "timestamp": "2026-01-03T12:34:56.789Z"
}
```

## Advanced Features

### MongoDB Integration
```python
from models.emotion_system import EmotionDatabase

# Connect to MongoDB
db = EmotionDatabase(
    mongo_uri="mongodb://localhost:27017",
    db_name="emotion_db",
    collection_name="detections"
)

# Store detection result
doc_id = db.insert_detection(result, session_id="session_123")

# Get session results
session_results = db.get_session_results("session_123")

# Get statistics
stats = db.get_emotion_statistics(session_id="session_123")
```

### Statistical Analysis
```python
from models.emotion_system import analyze_emotion_distribution, calculate_emotional_score

# Analyze distribution
analysis = analyze_emotion_distribution(results)
print(f"Dominant emotion: {analysis['dominant_emotion']}")
print(f"Average confidence: {analysis['average_confidence']:.2f}")

# Calculate emotional score
score = calculate_emotional_score(results)
print(f"Emotional score: {score:.2f}")  # 0-1 scale
```

## Model Details

- **Architecture**: EfficientNet-B0 with custom classifier
- **Input Size**: 224x224 RGB
- **Classes**: 8 emotions
- **Parameters**: ~5M (lightweight)
- **Accuracy**: Check `models/indian_emotion_model_summary.json`

## Emotion Classes

1. **Anger**: Angry, irritated, or frustrated expression
2. **Confused**: Puzzled or uncertain expression
3. **Excited**: Enthusiastic or energetic expression
4. **Fear**: Scared or anxious expression
5. **Happy**: Joyful or pleased expression
6. **Sadness**: Sad or sorrowful expression
7. **Surprised**: Shocked or amazed expression
8. **Thaughtful**: Contemplative or pensive expression

## Performance Tips

1. **GPU Acceleration**: Use CUDA-enabled PyTorch for faster inference
2. **Batch Processing**: Process multiple images in batches for efficiency
3. **Face Detection**: MediaPipe is faster than OpenCV Haar Cascade
4. **API Workers**: Use multiple workers in production (`--workers 4`)
5. **Caching**: Cache model in memory (done automatically)

## Testing

```bash
# Test single prediction
python -c "from models.emotion_system import predict_single_image; print(predict_single_image('models/best_new_emotion_model.pt', 'test.jpg'))"

# Test API (after starting server)
curl http://localhost:8000/health
```

## Troubleshooting

### Model Not Found
Ensure `best_new_emotion_model.pt` is in the `models/` directory. Train the model using `train_new_emotion_model.ipynb`.

### CUDA Out of Memory
Reduce batch size or use CPU:
```python
detector = EmotionDetector(model_path='...', device='cpu')
```

### Face Not Detected
- Ensure good lighting
- Face should be clearly visible
- Try adjusting padding parameter
- Check image quality

### API Not Starting
- Check port 8000 is not in use
- Install all requirements: `pip install -r requirements.txt`
- Verify Python version >= 3.8

## License
See project root for license information.

## Contact
For issues and questions, please refer to the main project documentation.
