@echo off
cd /d "%~dp0"
if not exist lib\pose_landmarker_lite.task (
  echo First run: downloading the pose model once. After this the game works offline.
  curl -L -o lib\pose_landmarker_lite.task https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task
)
python -c "import yt_dlp" 2>nul || (echo Installing yt-dlp once, so YouTube links work... & python -m pip install -q yt-dlp)
start http://localhost:8000
python server.py
pause
