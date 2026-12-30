"""
Start the Emotion Detection API Server

This script provides an easy way to start the FastAPI server with proper configuration.
"""

import os
import sys
import argparse
from pathlib import Path

def check_dependencies():
    """Check if all required packages are installed"""
    required = ['fastapi', 'uvicorn', 'torch', 'torchvision', 'timm', 'PIL', 'cv2']
    missing = []
    
    for package in required:
        try:
            if package == 'PIL':
                import PIL
            elif package == 'cv2':
                import cv2
            else:
                __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f" Missing dependencies: {', '.join(missing)}")
        print("\n Install with: pip install -r requirements.txt")
        return False
    
    return True

def check_model():
    """Check if model file exists"""
    model_path = Path(__file__).parent / 'app' / 'models' / 'best_new_emotion_model.pt'
    
    if not model_path.exists():
        print(f" Model not found: {model_path}")
        print("\n Train the model first using train_new_emotion_model.ipynb")
        return False
    
    print(f" Model found: {model_path}")
    file_size = model_path.stat().st_size / (1024 * 1024)
    print(f"   Size: {file_size:.2f} MB")
    return True

def main():
    parser = argparse.ArgumentParser(description='Start Emotion Detection API Server')
    parser.add_argument('--host', default='0.0.0.0', help='Host address (default: 0.0.0.0)')
    parser.add_argument('--port', type=int, default=8000, help='Port number (default: 8000)')
    parser.add_argument('--reload', action='store_true', help='Enable auto-reload (development)')
    parser.add_argument('--workers', type=int, default=1, help='Number of workers (production)')
    parser.add_argument('--skip-checks', action='store_true', help='Skip dependency and model checks')
    
    args = parser.parse_args()
    
    print("="*70)
    print(" EMOTION DETECTION API SERVER")
    print("="*70)
    
    # Run checks
    if not args.skip_checks:
        print("\n Checking dependencies...")
        if not check_dependencies():
            sys.exit(1)
        
        print("\n Checking model...")
        if not check_model():
            sys.exit(1)
    
    print("\n" + "="*70)
    print(" STARTING SERVER")
    print("="*70)
    print(f"   Host: {args.host}")
    print(f"   Port: {args.port}")
    print(f"   Workers: {args.workers}")
    print(f"   Reload: {args.reload}")
    print("\n   API Docs: http://{args.host}:{args.port}/docs")
    print(f"   Health Check: http://{args.host}:{args.port}/health")
    print("="*70)
    print("\n Press Ctrl+C to stop the server\n")
    
    # Start server
    import uvicorn
    
    try:
        uvicorn.run(
            "app.main:app",
            host=args.host,
            port=args.port,
            reload=args.reload,
            workers=args.workers if not args.reload else 1,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n\n Server stopped")
    except Exception as e:
        print(f"\n Error starting server: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
