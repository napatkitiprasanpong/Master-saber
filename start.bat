@echo off
cd /d "%~dp0"
set PY=python
where python >nul 2>nul || set PY=py
where %PY% >nul 2>nul || (
  echo.
  echo Python is not installed yet. Opening the download page.
  echo Install it, TICK "Add Python to PATH", then double-click start.bat again.
  start https://www.python.org/downloads/
  pause
  exit /b
)
if not exist lib\pose_landmarker_lite.task (
  echo First run: downloading the pose model once. After this the game works offline.
  curl -L -o lib\pose_landmarker_lite.task https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task
)
echo Checking yt-dlp (kept up to date, YouTube changes often), MP3 converter and phone certificate tools...
%PY% -m pip install -q -U "yt-dlp[default]" imageio-ffmpeg cryptography
start http://localhost:8000
%PY% server.py
pause
