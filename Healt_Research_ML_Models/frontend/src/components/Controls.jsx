import React from 'react';
import './Controls.css';

const Controls = ({ micOn, cameraOn, onToggleMic, onToggleCamera, onLeave }) => {
  return (
    <div className="controls-container">
      <div className="controls-group">
        <button
          className={`btn btn-secondary ${micOn ? 'active' : ''}`}
          onClick={onToggleMic}
          title={micOn ? 'Mute' : 'Unmute'}
        >
          {micOn ? '🎤' : '🔇'}
        </button>

        <button
          className={`btn btn-secondary ${cameraOn ? 'active' : ''}`}
          onClick={onToggleCamera}
          title={cameraOn ? 'Stop Camera' : 'Start Camera'}
        >
          {cameraOn ? '📹' : '📷'}
        </button>
      </div>

      <button className="btn btn-danger" onClick={onLeave}>
        End Call
      </button>
    </div>
  );
};

export default Controls;
