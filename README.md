# Master Saber

A webcam motion-capture exercise rhythm game that runs in your browser. Blocks fly at you in time with the music, and you punch, kick, squat, lean and stretch to hit or dodge them. No controllers or headset.

> **Status: v0.15.0, early development.** Some features have been checked in headless Chromium with synthetic poses, but the game has not yet been tested or tuned with a real camera. Expect detection thresholds to need adjustment.

## Features

**Gameplay**
- Punches, hooks, uppercuts, kicks, squats, lunges, jumping jacks, stretches and more
- Obstacles to duck, lean, step or hop around
- Easy, Normal and Hard, plus automatic difficulty
- MP3 import with automatically generated beatmaps, and a timeline map editor
- Ghost demos that show each new move before it arrives

**Fitness**
- Warm-up, main set and cool-down with a breathing guide
- Programs such as Desk break, Morning wake-up and Cardio burn
- Form score and tips, estimated calories, weekly goal and CSV export

**Accessibility and display**
- Seated, low-impact, one-arm and mirrored modes
- Color-blind colors, text size, Thai and English (block labels are in English)
- Four themes, and optional VRM avatar upload

## Quick start

You need [Python 3](https://www.python.org/), a webcam and a modern browser.

**Windows:** double-click `start.bat`.

**macOS / Linux:**

```bash
curl -L -o lib/pose_landmarker_lite.task https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task
python3 -m http.server 8000
```

Then open <http://localhost:8000> and allow camera access.

The first run needs internet to download the pose model. After that the game works offline. Opening `index.html` directly will not work.

## Play on a phone

Phones only allow camera access over HTTPS, so host the game with GitHub Pages.

1. On a computer, download the pose model into `lib/` (run `start.bat` once, or use the `curl` command above).
2. Push everything to the repo, including `lib/pose_landmarker_lite.task`.
3. In the repo, open **Settings > Pages**, choose **Deploy from a branch**, then select `main` and `/ (root)`.
4. Open the Pages link on your phone and allow camera access.
5. To install it, use **Add to Home Screen** (Safari) or **Install app** (Chrome).

Stand the phone in landscape on a stable surface, out of swinging range, and step back until your whole body is in view. For offline play, open the game twice while online first.

The phone layout has not yet been tested on a real phone.

## Controls

| Key | Action |
| --- | --- |
| `P` | Pause or resume |
| `Q` | End the session |
| `[` / `]` | Adjust hit timing |

You can also use the on-screen buttons and hand-hover menus. Crossing your arms pauses the game.

## Adding bundled songs (optional)

Put audio files in `music/` and list them in `songs.json`:

```json
[{ "name": "Track name", "file": "track.mp3" }]
```

Only add music you have the right to share.

## Project structure

```
index.html           Game
lib/                 MediaPipe, three.js, three-vrm and the avatar code
sw.js                Offline caching
manifest.webmanifest Installable app settings
start.bat            Windows launcher
CURRENT_GAME.md      Current state and patch notes
UPDATE.md            Update log
```

## Privacy

Camera video is processed on your device. It is not uploaded or recorded. Stats and your avatar are stored in your browser.

## Safety

This is a fitness game, not a medical device. Clear the space around you before playing. Talk to a doctor first if you have a heart, joint or balance condition, are pregnant, or have not exercised in a long time. Stop if you feel pain, dizziness, chest discomfort or shortness of breath.

## Built with

- [MediaPipe Pose Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker)
- [three.js](https://threejs.org/)
- [three-vrm](https://github.com/pixiv/three-vrm)
