#!/bin/sh
# Mac: double-click this file (first time: right-click > Open).
cd "$(dirname "$0")"
if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 is not installed. Opening the download page."
  echo "Install it, then double-click start.command again."
  open https://www.python.org/downloads/ 2>/dev/null || true
  exit 1
fi
[ -f lib/pose_landmarker_lite.task ] || curl -L -o lib/pose_landmarker_lite.task https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task
python3 -m pip install -q -U "yt-dlp[default]" imageio-ffmpeg cryptography 2>/dev/null || python3 -m pip install -q --user -U "yt-dlp[default]" imageio-ffmpeg cryptography
(sleep 3; open http://localhost:8000 2>/dev/null) &
python3 server.py
