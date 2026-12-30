# Health Research - Video Consultation Platform

A modern, React-based healthcare video consultation platform with Agora real-time communication.

## Features

✨ **Modern UI Design** - Professional, attractive interface with smooth animations
🎥 **High-Quality Video Calls** - Powered by Agora RTC technology
🔊 **Audio/Video Controls** - Easy toggle for microphone and camera
📱 **Responsive Design** - Works on desktop, tablet, and mobile devices
🔒 **Secure Calls** - Token-based authentication

## Prerequisites

- Node.js (v14 or higher)
- npm or yarn
- Agora App ID
- Backend server running on http://localhost:8000

## Installation

1. Install dependencies:
```bash
npm install
```

2. Update the token server URL in `src/components/VideoCall.jsx`:
```javascript
const TOKEN_SERVER = 'http://your-backend-url:8000/token';
```

3. Make sure your Agora App ID is set correctly in `src/components/VideoCall.jsx`:
```javascript
const APP_ID = 'your-agora-app-id';
```

## Running the Application

### Development Mode
```bash
npm start
```

The application will open at `http://localhost:3000`

### Production Build
```bash
npm run build
```

This creates an optimized production build in the `build/` folder.

## Usage

1. **Join a Call**
   - Enter a channel name in the input field
   - Click "Join Call" to connect

2. **Control Media**
   - Click the microphone icon to toggle audio
   - Click the camera icon to toggle video
   - Click "End Call" to disconnect

3. **Multiple Participants**
   - Share the same channel name with others to join the same call
   - Video streams appear automatically when participants join

## Architecture

```
src/
├── App.jsx           # Main application component
├── App.css           # Global styles
├── index.js          # React entry point
└── components/
    ├── VideoCall.jsx       # Video call logic and UI
    ├── VideoCall.css       # Video call styles
    ├── Controls.jsx        # Call control buttons
    └── Controls.css        # Control styles
```

## Troubleshooting

### "Failed to get token from server"
- Make sure your backend server is running on the configured URL
- Check that the `/token` endpoint is accessible

### "Cannot read properties of null"
- Ensure Agora SDK is loaded from the CDN
- Check browser console for specific errors

### "Permission denied for camera/microphone"
- Grant camera and microphone permissions in your browser
- Check browser privacy settings

## Browser Support

- Chrome 60+
- Firefox 55+
- Safari 12+
- Edge 79+

## Technologies Used

- **React 18** - UI framework
- **Agora RTC SDK** - Real-time communication
- **CSS3** - Styling with gradients, animations, and flexbox
- **JavaScript ES6+** - Modern JavaScript features

## License

This project is part of the Health Research Platform. All rights reserved.

## Support

For issues or questions, contact the development team.
