# Quick Start Guide - Health Research Video Call App

## 🚀 Getting Started

### Step 1: Install Dependencies
```bash
cd frontend
npm install
```

### Step 2: Configure Backend URL
Edit `src/components/VideoCall.jsx` and update:
```javascript
const TOKEN_SERVER = 'http://localhost:8000/token';
```

If your backend runs on a different URL/port, update this accordingly.

### Step 3: Start the Backend
In another terminal, start your FastAPI backend:
```bash
cd Healt_Research_ML_Models/backend
python start_api.py
```

### Step 4: Start the React App
```bash
npm start
```

The app will automatically open at `http://localhost:3000`

## 🎥 Testing the Video Call

### Single Computer Test
1. Open the app in two browser tabs
2. In Tab 1: Enter channel "test123" → Click "Join Call"
3. In Tab 2: Enter channel "test123" → Click "Join Call"
4. Both videos should now appear

### Multiple Computers Test
1. Get your computer's IP address
2. Update `TOKEN_SERVER` to use your IP instead of localhost
3. Share the URL with others on the same network
4. Both users enter the same channel name

## 🎮 Controls

| Button | Action |
|--------|--------|
| 🎤 | Toggle microphone on/off |
| 📹 | Toggle camera on/off |
| End Call | Leave the call |

## ✅ Checklist Before Testing

- [ ] Backend server is running on `/token` endpoint
- [ ] Agora App ID is valid
- [ ] Camera/Microphone permissions granted in browser
- [ ] Channel name is entered
- [ ] Both participants use the same channel name

## 📊 Architecture

```
Frontend (React)
    ↓
    ↓ (Token Request)
    ↓
Backend (FastAPI)
    ↓
    ↓ (Token Response)
    ↓
Agora RTC Cloud
    ↓
    ↓ (Real-time Video/Audio)
    ↓
Other Participants
```

## 🐛 Troubleshooting

### "Connection Error"
- Check if backend is running
- Verify TOKEN_SERVER URL is correct
- Check firewall settings

### "No video showing"
- Allow camera access in browser
- Check camera is not in use by another app
- Refresh the page

### "No audio"
- Allow microphone access in browser
- Check microphone is not muted in system settings
- Test microphone in browser settings

## 📝 Environment Variables (Optional)

Create `.env` file in frontend folder:
```
REACT_APP_AGORA_APP_ID=your_app_id
REACT_APP_TOKEN_SERVER=http://localhost:8000
```

Then update VideoCall.jsx to use these values.

## 🎨 Customization

### Change Colors
Edit `src/App.css` and modify the gradient:
```css
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
```

### Change Layout
Edit `src/components/VideoCall.css` to adjust grid:
```css
grid-template-columns: 1fr 1fr; /* 2:1, 1:2, etc. */
```

## 📱 Mobile Deployment

For mobile testing:
1. Deploy React app to a web server
2. Update TOKEN_SERVER to your backend URL
3. Share the web URL with mobile devices
4. Ensure HTTPS for production

## 🔗 Useful Links

- [Agora Documentation](https://docs.agora.io)
- [React Documentation](https://react.dev)
- [FastAPI Documentation](https://fastapi.tiangolo.com)

---

**Happy Video Calling! 🎉**
