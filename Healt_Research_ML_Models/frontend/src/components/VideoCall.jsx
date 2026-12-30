import React, { useState, useRef, useEffect } from 'react';
import Controls from './Controls';
import './VideoCall.css';
import { useParams, useLocation,useNavigate } from "react-router-dom";

const VideoCall = () => {
  const [channelName, setChannelName] = useState('S202523');
  const [joined, setJoined] = useState(false);
  const [micOn, setMicOn] = useState(true);
  const [cameraOn, setCameraOn] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  
  // Emotion prediction tracking
  const [predictions, setPredictions] = useState([]);
  const [callStartTime, setCallStartTime] = useState(null);
  const [isSavingPredictions, setIsSavingPredictions] = useState(false);

  const agoraClientRef = useRef(null);
  const audioTrackRef = useRef(null);
  const videoTrackRef = useRef(null);
  const localVideoRef = useRef(null);
  const remoteVideoRef = useRef(null);
  const [saveResult, setSaveResult] = useState(null);


  //prediction part
  const predictionIntervalRef = useRef(null);
  const canvasRef = useRef(document.createElement("canvas"));

  const APP_ID = 'f84298e9180448cfb3d26e3ec61e49db';
  // Use environment variable or default to the working IP address
  const TOKEN_SERVER = process.env.REACT_APP_TOKEN_SERVER || 'http://10.78.205.12:8000/token';
  const Predict_SERVER = 'http://10.78.205.12:8000';

  const { session_id } = useParams();
  const navigate = useNavigate();

  console.log("session_id from route params:", session_id);
const location = useLocation();

// ✅ Get doctor id from localStorage
const doctorId = localStorage.getItem("doctor_id");
console.log("👨‍⚕️ Doctor ID from localStorage:", doctorId);

// ✅ Get patient id from route state
const patientId = location.state?.patientId;
console.log("👤 Patient ID from route state:", patientId);

  useEffect(() => {
    const initAgora = () => {
      // Wait for Agora SDK to be available
      if (!window.AgoraRTC) {
        console.error('Agora RTC SDK not loaded');
        setError('Agora SDK failed to load. Please refresh the page.');
        return;
      }

      try {
        agoraClientRef.current = window.AgoraRTC.createClient({
          mode: 'rtc',
          codec: 'vp8',
        });
        console.log('✓ Agora client initialized');
        console.log('📡 Token Server:', TOKEN_SERVER);
      } catch (err) {
        console.error('Failed to initialize Agora client:', err);
        setError('Failed to initialize video call');
      }
    };

    // Check if SDK is already loaded
    if (window.AgoraRTC) {
      initAgora();
    } else {
      // Wait for SDK to load
      const checkInterval = setInterval(() => {
        if (window.AgoraRTC) {
          clearInterval(checkInterval);
          initAgora();
        }
      }, 100);

      // Clear interval after 10 seconds
      const timeout = setTimeout(() => clearInterval(checkInterval), 10000);
      return () => clearTimeout(timeout);
    }

    // Cleanup on unmount - leave channel if still connected
    return () => {
      if (agoraClientRef.current) {
        agoraClientRef.current.leave().catch(err => {
          console.error('Error leaving channel on unmount:', err);
        });
      }
    };
  }, [TOKEN_SERVER]);

  const handleJoin = async () => {
    if (!channelName.trim()) {
      setError('Please enter a channel name');
      return;
    }

    // Prevent multiple join attempts
    if (joined) {
      setError('Already in a call. Please leave first.');
      return;
    }

    // Check if client is ready
    if (!agoraClientRef.current) {
      setError('Agora client not ready. Please refresh the page.');
      return;
    }

    setLoading(true);
    setError('');

    try {
      // First, ensure client is not already connected
      if (agoraClientRef.current.uid) {
        console.log('⚠️ Client already connected, leaving first...');
        await agoraClientRef.current.leave();
      }

      // Get token from backend - web/doctor uses UID 1000
      const doctorUid = 1000;
      const response = await fetch(
        `${TOKEN_SERVER}?channel=${channelName}&uid=${doctorUid}`
      );

      if (!response.ok) {
        throw new Error(`Server error: ${response.status} ${response.statusText}`);
      }

      const data = await response.json();

      console.log('📞 Attempting to join channel with UID:', doctorUid);
      console.log('Token response:', { uid: data.uid, channel: data.channel, appId: data.appId });

      // Join the channel FIRST with the same client
      // Use UID 1000 for doctor/web app (patient uses 1002)
      await agoraClientRef.current.join(
        APP_ID,
        channelName,
        data.token,
        doctorUid  // Doctor UID on web (consistent across platforms)
      );

      console.log(`✓ Successfully joined channel: ${channelName} with UID: ${doctorUid}`);

      // ===== SET CALL START TIME =====
      setCallStartTime(new Date());
      console.log('⏱️ Call started at:', new Date().toISOString());

      // ===== REGISTER EVENT LISTENERS IMMEDIATELY AFTER JOINING (BEFORE PUBLISHING) =====
      // This ensures all events are captured before any remote users publish
      let remoteUserRef = null;

      // Listen for when remote users JOIN the channel
      agoraClientRef.current.on('user-joined', (user) => {
        console.log(`🔔 User joined the channel - UID: ${user.uid}, type: ${user.userData}`);
      });

      // Listen for when remote users PUBLISH their video/audio
      agoraClientRef.current.on('user-published', async (user, mediaType) => {
        console.log(`📢 Remote user published ${mediaType}, UID: ${user.uid}`);
        console.log(`   User object:`, user);
        console.log(`   Media type: ${mediaType}`);
        
        try {
          // CRITICAL: Subscribe to the remote user's stream FIRST
          console.log(`   Subscribing to remote ${mediaType}...`);
          await agoraClientRef.current.subscribe(user, mediaType);
          console.log(`   ✓ Subscription successful for ${mediaType}`);

          // Now handle video playback
          if (mediaType === 'video') {
            console.log(`   Attempting to play remote video...`);
            const remoteVideoDiv = document.getElementById('remote-video');
            
            if (!remoteVideoDiv) {
              console.warn(`❌ Remote video container not found in DOM`);
              return;
            }

            // Check if user has valid video track
            if (!user.videoTrack) {
              console.warn(`❌ User object missing videoTrack:`, user);
              return;
            }

            // Clear previous content and play new video
            remoteVideoDiv.innerHTML = '';
            console.log(`   Playing video track to remote-video container...`);
            await user.videoTrack.play(remoteVideoDiv);
            console.log(`   ✓ Remote video now playing from UID: ${user.uid}`);
            remoteUserRef = user.uid;
          }

          // START prediction loop
          if (!predictionIntervalRef.current) {

            predictionIntervalRef.current = setInterval(() => {

              captureAndPredict();

            }, 5000);

            console.log("✓ Prediction loop started");

          }

          // Handle audio playback
          if (mediaType === 'audio') {
            console.log(`   Attempting to play remote audio...`);
            if (!user.audioTrack) {
              console.warn(`❌ User object missing audioTrack:`, user);
              return;
            }
            await user.audioTrack.play();
            console.log(`   ✓ Remote audio now playing from UID: ${user.uid}`);
          }
        } catch (err) {
          console.error(`❌ CRITICAL ERROR subscribing to ${mediaType} from UID ${user.uid}:`, err);
          console.error(`   Error details:`, {
            name: err.name,
            message: err.message,
            stack: err.stack
          });
        }
      });

      // Listen for when remote users UNPUBLISH
      agoraClientRef.current.on('user-unpublished', (user, mediaType) => {
        console.log(`❌ User unpublished ${mediaType} - UID: ${user.uid}`);
        if (mediaType === 'video') {
          const remoteVideoDiv = document.getElementById('remote-video');
          if (remoteVideoDiv) {
            remoteVideoDiv.innerHTML = '';
          }
          remoteUserRef = null;
        }
      });

      // Monitor connection state
      agoraClientRef.current.on('connection-state-change', (curState, prevState, reason) => {
        console.log(`📡 Connection state: ${prevState} → ${curState} (${reason})`);
      });

      // Listen for when remote users LEAVE
      agoraClientRef.current.on('user-left', (user) => {

        console.log(`🔔 User left the channel - UID: ${user.uid}`);
        const remoteVideoDiv = document.getElementById('remote-video');
        if (remoteVideoDiv) {
          remoteVideoDiv.innerHTML = '';
        }
        remoteUserRef = null;

        // ✅ STOP prediction
        if (predictionIntervalRef.current) {

          clearInterval(predictionIntervalRef.current);

          predictionIntervalRef.current = null;

          console.log("✓ Prediction stopped");

        }

      });

      console.log('✓ Event listeners registered BEFORE publishing');

      // ===== NOW SET JOINED STATE AND RENDER UI =====
      setJoined(true);

      // Wait for DOM to render the video containers
      await new Promise(resolve => setTimeout(resolve, 200));

      // ===== CREATE LOCAL TRACKS =====
      console.log('🎤 Creating microphone track...');
      audioTrackRef.current = await window.AgoraRTC.createMicrophoneAudioTrack();
      console.log('✓ Microphone track created');

      console.log('🎥 Creating camera track...');
      videoTrackRef.current = await window.AgoraRTC.createCameraVideoTrack();
      console.log('✓ Camera track created');

      // Wait a bit more to ensure refs are updated
      await new Promise(resolve => setTimeout(resolve, 100));

      // ===== PLAY LOCAL VIDEO =====
      const localVideoDiv = document.getElementById('local-video');
      if (!localVideoDiv) {
        throw new Error('❌ Local video container not found in DOM');
      }

      console.log('📺 Playing local video to local-video container...');
      await videoTrackRef.current.play('local-video', {
        fit: 'contain'
      });
      console.log('✓ Local video now playing');

      // ===== PUBLISH LOCAL TRACKS =====
      console.log('📤 Publishing audio and video tracks...');
      await agoraClientRef.current.publish([
        audioTrackRef.current,
        videoTrackRef.current,
      ]);
      console.log('✓ Tracks published successfully - now waiting for remote users...');
    } catch (err) {
      const errorMsg = err.message || 'Failed to join the call';
      setError(errorMsg);
      console.error('❌ Join error:', err);
      console.error('Error details:', {
        name: err.name,
        message: err.message,
        stack: err.stack
      });
      // Reset joined state if there was an error
      setJoined(false);
    } finally {
      setLoading(false);
    }
  };

  const handleLeave = async () => {
    if (!joined) return;

    try {
      setIsSavingPredictions(true);
      
      // ===== SAVE EMOTION PREDICTIONS TO DATABASE =====
      if (predictions.length > 0 && callStartTime) {
        console.log(`💾 Saving ${predictions.length} emotion predictions to database...`);
        
        try {
          const callEndTime = new Date();
          
          const saveResponse = await fetch(
            `${Predict_SERVER}/api/emotion/predictions/save`,
            {
              method: 'POST',
              headers: {
                'Content-Type': 'application/json',
              },
              body: JSON.stringify({
                session_id: session_id,
                doctor_id: doctorId,  // Use the doctor ID from localStorage
                patient_id: patientId,  // Use the patient ID from route state
                predictions: predictions,
                call_start_time: callStartTime.toISOString(),
                call_end_time: callEndTime.toISOString(),
                notes: `Video consultation session - ${predictions.length} emotions detected`
              })
            }
          );

          if (saveResponse.ok) {
            const result = await saveResponse.json();
            console.log('✅ Predictions saved successfully:', result);

            await fetch(`${Predict_SERVER}/api/doctors/session/complete-status`, {
              method: "POST",
              headers: {
                "Content-Type": "application/json",
              },
              body: JSON.stringify({
                session_id: session_id,
                status: "completed",
                notes: "Video consultation finished"
              })
            });

console.log("✅ Session marked as completed");
            navigate(`/mood-predictions/${session_id}`);
            // ✅ Store result for UI display
            
          } else {
                console.warn('⚠️ Failed to save predictions:', await saveResponse.text());
              }
        } catch (err) {
              console.error('❌ Error saving predictions:', err);
        }
      } else if (predictions.length === 0) {
        console.log('⚠️ No predictions to save');
      }

      // ===== CLOSE AUDIO TRACK =====
      if (audioTrackRef.current) {
        audioTrackRef.current.close();
        audioTrackRef.current = null;
      }

      // Close video track
      if (videoTrackRef.current) {
        videoTrackRef.current.close();
        videoTrackRef.current = null;
      }

      // Leave the channel
      if (agoraClientRef.current) {
        await agoraClientRef.current.leave();
      }

      // Clear video containers using refs
      if (localVideoRef.current) {
        localVideoRef.current.innerHTML = '';
      }
      if (remoteVideoRef.current) {
        remoteVideoRef.current.innerHTML = '';
      }
      if (predictionIntervalRef.current) {
        clearInterval(predictionIntervalRef.current);
        predictionIntervalRef.current = null;
      }

      setJoined(false);
      setMicOn(true);
      setCameraOn(true);
      setError('');
      setIsSavingPredictions(false);
      setPredictions([]);  // Clear predictions after leaving
      setCallStartTime(null);  // Clear call start time
      console.log('✓ Left the call successfully');
    } catch (err) {
      console.error('❌ Leave error:', err);
      setError('Error leaving call: ' + err.message);
      setIsSavingPredictions(false);  // Reset saving state on error
    }
  };

  const toggleMic = () => {
    if (!joined || !audioTrackRef.current) return;

    audioTrackRef.current.setMuted(!micOn);
    setMicOn(!micOn);
  };

  const toggleCamera = () => {
    if (!joined || !videoTrackRef.current) return;

    videoTrackRef.current.setMuted(!cameraOn);
    setCameraOn(!cameraOn);
  };

  //function to capture frames
  const captureAndPredict = async () => {
    try {
      const remoteContainer = document.getElementById("remote-video");

      if (!remoteContainer) return;

      const video = remoteContainer.querySelector("video");

      if (!video || video.videoWidth === 0) return;

      const canvas = canvasRef.current;
      const ctx = canvas.getContext("2d");

      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;

      ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

      const base64Image = canvas.toDataURL("image/jpeg", 0.7);

      const response = await fetch(`${Predict_SERVER}/api/emotion/predict/base64`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            image: base64Image,
            detect_face: true,
          }),
        });

        if (!response.ok) throw new Error("Prediction failed");

        const result = await response.json();

        setSaveResult({
              dominantEmotion: result.emotion,
              averageConfidence: result.confidence,
            });

        console.log("😊 Emotion:", result.emotion, "| Confidence:", result.confidence);

        // ===== STORE PREDICTION IN STATE =====
        const newPrediction = {
          timestamp: new Date().toISOString(),
          emotion: result.emotion,
          confidence: result.confidence,
          model: "EfficientNet-B0"
        };
        
        setPredictions(prev => [...prev, newPrediction]);
        console.log(`📊 Stored prediction (Total: ${predictions.length + 1})`);

      } catch (err) {
        console.error("❌ Prediction error:", err);
      }
  };

  return (
    <div className="video-call-container">
      <div className="video-setup-section">
        {!joined && (
          <div className="setup-card">
            <div className="setup-header">
              <h2>Join Consultation</h2>
              <p>Enter your channel ID to start the video call</p>
            </div>

            {error && <div className="error-message">{error}</div>}

            <div className="input-group">
              <label htmlFor="channel-input">Channel ID</label>
              <input
                id="channel-input"
                type="text"
                value={channelName}
                onChange={(e) => setChannelName(e.target.value)}
                placeholder="Enter channel name"
                disabled={loading}
                className="channel-input"
              />
            </div>

            <button
              onClick={handleJoin}
              disabled={loading}
              className="btn btn-primary btn-large"
            >
              {loading ? 'Connecting...' : 'Join Call'}
            </button>
          </div>
        )}

        {joined && (
          <div className="video-section">
            <Controls
              micOn={micOn}
              cameraOn={cameraOn}
              onToggleMic={toggleMic}
              onToggleCamera={toggleCamera}
              onLeave={handleLeave}
            />

            <div className="videos-grid">
              <div className="video-wrapper">
                <div className="video-label">You</div>
                <div 
                  ref={localVideoRef}
                  id="local-video" 
                  className="video-frame local-video"
                ></div>
              </div>

              <div className="video-wrapper">
                <div className="video-label">Participant</div>
                <div 
                  ref={remoteVideoRef}
                  id="remote-video" 
                  className="video-frame remote-video"
                ></div>
              </div>
            </div>
          </div>
        )}
        {joined && saveResult && (
  <div className="emotion-summary-card">
    <h3>🧠 Live Emotion Detection</h3>

    <div className="summary-row">
      <strong>Current Emotion:</strong>
      <span>{saveResult.dominantEmotion}</span>
    </div>

    <div className="summary-row">
      <strong>Confidence:</strong>
      <span>{(saveResult.averageConfidence * 100).toFixed(2)}%</span>
    </div>
  </div>
)}
      </div>
    </div>
  );
};

export default VideoCall;
