#!/bin/sh
cd "$(dirname "$0")"
[ -f lib/pose_landmarker_lite.task ] || curl -L -o lib/pose_landmarker_lite.task https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task
python3 -m pip install -q -U "yt-dlp[default]" imageio-ffmpeg cryptography
python3 server.py
