@echo off
cd /d "%~dp0"
if not exist lib\pose_landmarker_lite.task (
  echo First run: downloading the pose model once. After this the game works offline.
  curl -L -o lib\pose_landmarker_lite.task https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task
)
start http://localhost:8000
python -m http.server 8000
pause
