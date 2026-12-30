import time
import os
from datetime import datetime
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from .api.patient_routes import router as patient_router
from .api.doctor_routes import router as doctor_router
from .api.session_routes import router as session_router
from .api.emotion_api import router as emotion_router
from .RtcTokenBuilder import RtcTokenBuilder, Role_Publisher
from .database.mongodb import client, init_collections
from .api.patient_routes import router as patient_router

load_dotenv()

app = FastAPI()

#  INCLUDE ROUTER
# app.include_router(patient_router, prefix="/api/patients", tags=["Patients"])
#  INCLUDE ROUTERS
app.include_router(patient_router, prefix="/api/patients", tags=["Patients"])
app.include_router(doctor_router, prefix="/api/doctors", tags=["Doctors"])
app.include_router(session_router, prefix="/api/sessions", tags=["Sessions"])
app.include_router(emotion_router, prefix="/api/emotion", tags=["Emotion"])
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

APP_ID = os.getenv("AGORA_APP_ID")
APP_CERTIFICATE = os.getenv("AGORA_APP_CERTIFICATE")

# Log configuration on startup
if not APP_ID or not APP_CERTIFICATE:
    print("❌ CRITICAL: AGORA_APP_ID or AGORA_APP_CERTIFICATE not set in .env")
else:
    print("✅ Agora credentials loaded")
    print(f"   APP_ID: {APP_ID[:10]}...")

# Track active sessions (for debugging)
active_sessions = {}

@app.get("/token")
def generate_token(channel: str = Query(...), uid: int = 0):
    """Generate Agora RTC token for video calls.
    
    Args:
        channel: Agora channel name
        uid: User ID (0=auto-assign, >0=specific UID)
               - 1000: Doctor/Web user
               - 1001: Doctor on Flutter
               - 1002: Patient on Flutter
    """
    timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
    
    print(f"\n{'='*70}")
    print(f"[{timestamp}] 📡 TOKEN REQUEST")
    print(f"{'='*70}")
    print(f"Channel: {channel}")
    print(f"Requested UID: {uid}")
    
    # Validate required parameters
    if not channel or not channel.strip():
        print("❌ ERROR: Channel name is empty!")
        return {"error": "Channel name required"}
    
    if not APP_ID or not APP_CERTIFICATE:
        print("❌ ERROR: Agora credentials not configured!")
        return {"error": "Server not configured"}
    
    expiration = 3600  # 1 hour token validity
    
    # Assign UID logic
    if uid > 0:
        actual_uid = uid
        print(f"✅ Using requested UID: {actual_uid}")
    else:
        actual_uid = 0
        print(f"⚠️  Using auto-assigned UID: {actual_uid}")
    
    try:
        # Build token
        token = RtcTokenBuilder.build_token_with_uid(
            APP_ID,
            APP_CERTIFICATE,
            channel,
            actual_uid,
            Role_Publisher,
            expiration,
            expiration
        )
        
        print(f"✅ Token generated successfully")
        print(f"   Token length: {len(token)} chars")
        print(f"   Token preview: {token[:30]}...")
        
        # Track session
        if channel not in active_sessions:
            active_sessions[channel] = []
        active_sessions[channel].append({
            "uid": actual_uid,
            "timestamp": timestamp,
            "type": "doctor" if actual_uid in [1000, 1001] else "patient"
        })
        
        print(f"   Active users in '{channel}': {len(active_sessions[channel])}")
        for user in active_sessions[channel]:
            print(f"      - UID {user['uid']} ({user['type']}) at {user['timestamp']}")
        
        response = {
            "token": token,
            "uid": actual_uid,
            "channel": channel,
            "appId": APP_ID
        }
        
        print(f"\n✅ RESPONSE:")
        print(f"   uid: {response['uid']}")
        print(f"   channel: {response['channel']}")
        print(f"   token: {response['token'][:50]}...")
        print(f"{'='*70}\n")
        
        return response
        
    except Exception as e:
        print(f"❌ ERROR generating token: {str(e)}")
        print(f"   Exception type: {type(e).__name__}")
        import traceback
        traceback.print_exc()
        print(f"{'='*70}\n")
        return {"error": str(e)}


@app.get("/debug/sessions")
def get_active_sessions():
    """DEBUG: Get active sessions and users"""
    return {
        "timestamp": datetime.now().isoformat(),
        "active_sessions": active_sessions,
        "configs": {
            "app_id_set": bool(APP_ID),
            "certificate_set": bool(APP_CERTIFICATE),
            "cors_enabled": True
        }
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "agora_configured": bool(APP_ID and APP_CERTIFICATE)
    }


@app.on_event("startup")
async def startup_db():
    print("\n" + "="*70)
    print("🚀 BACKEND STARTUP")
    print("="*70)
    try:
        if client is not None:
            await client.admin.command("ping")
            print("✓ MongoDB Connected Successfully")
            await init_collections()
        else:
            print("✓ Using in-memory database")
            await init_collections()
    except Exception as e:
        print("✗ Database initialization failed:", str(e))
    print("="*70 + "\n")


@app.on_event("shutdown")
async def shutdown_db():
    if client is not None:
        client.close()
        print("✓ MongoDB Connection Closed")
    else:
        print("✓ In-memory database closed")