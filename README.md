# Master Saber

A webcam motion-capture exercise rhythm game that runs in your browser. Blocks fly at you in time with the music, and you punch, kick, squat, lean and stretch to hit or dodge them. No controllers or headset.

> **Status: v0.17.0, early development.** Some features have been checked in headless Chromium with synthetic poses, but the game has not yet been tested or tuned with a real camera. Expect detection thresholds to need adjustment.

## Song library on your own computer (all devices)

Run `start.bat` (Windows) or `./start.sh` on the computer that should keep the songs. It installs and updates `yt-dlp`, an MP3 converter and the certificate tool once, then prints two addresses:

- `http://localhost:8000` for this computer.
- `https://<this computer's address>:8443` for phones and tablets on the same Wi-Fi. The first visit shows a certificate warning because the server made the certificate itself. Continue once and the camera works. Plain `http://` addresses do not get the camera on phones.

What you can do in the menu:

- **Paste a YouTube link and start.** The server downloads it as MP3 into the `songs/` folder and builds the beatmap. The song stays in the library.
- **Save the YouTube link to the library** downloads without starting the game.
- **Your MP3:** choosing a file also uploads it to the library.
- **Server library** lists every saved song, on every device. Pick one and press Start game. **Remove selected song** deletes it.

The server only answers your own network and this computer, never the internet. Do not forward a port to it. If Windows asks about the firewall the first time, allow private networks. If YouTube downloads stop working, run `python -m pip install -U yt-dlp` (`start.bat` does this every time). Only use songs you are allowed to download.

## Features

**Gameplay**
- Punches, hooks, uppercuts, kicks, squats, lunges, jumping jacks, stretches and more
- Obstacles to duck, lean, step or hop around
- Kids, Dance and Yoga flow modes, plus calf raises and yoga poses (mountain, chair, warrior, tree)
- Easy, Normal and Hard, plus automatic difficulty and an Intensity setting (Classic, Intense, Extreme) for more moves per second
- MP3 or YouTube link import with automatically generated beatmaps, and a timeline map editor
- Ghost demos that show each new move before it arrives

**Fitness**
- Warm-up, main set and cool-down with a breathing guide
- Programs such as Desk break, Morning wake-up and Cardio burn
- Form score and tips, including a heels-down tip for squats and lunges, estimated calories, weekly goal and CSV export

**Accessibility and display**
- Seated, low-impact, one-arm and mirrored modes
- Color-blind colors, text size, Thai and English (block labels are in English)
- Every stage includes every pose at least once (spread across the stage; Seated / Low impact still swap in the nearest safe move). Very short stages may not have room for all of them. Dance, Yoga and Zen keep their own fixed sets
- First-person view by default (the camera sits at your eyes, you see only your hands and sabers); switch to "Behind you" under Camera view in the menu
- Four themes, and optional VRM avatar upload

## Quick start

You need [Python 3](https://www.python.org/), a webcam and a modern browser.

**Windows:** double-click `start.bat`.

**macOS / Linux:**

```bash
curl -L -o lib/pose_landmarker_lite.task https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task
python3 -m pip install yt-dlp   # optional, for YouTube links
python3 server.py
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

## Using a YouTube link

Paste a link into **Music and timing > or a YouTube link**. No MP3 is needed.

- **With the helper (best):** `start.bat` or `python server.py` fetches the audio on your own computer (using `yt-dlp`, installed automatically by `start.bat`) and the game analyzes it like an MP3, so blocks follow the real beats. Downloaded audio is cached in `.ytcache/`; delete the folder any time. If it stops working, update with `python -m pip install -U yt-dlp`.
- **Public audio service (no helper, works on phones):** if the helper is not running and no tempo is set, the game asks a public Piped service for the audio, downloads it and analyzes it like an MP3. About 17 built-in services plus the live public list are tried, four at a time. They break often and may block requests, and using them can go against YouTube's terms. You can enter your own Piped API address under the link. If every service fails, the game falls back to the option below.
- **Without the helper:** the song plays through the YouTube player (small box, bottom right) and the map is built from a tempo. Open **Tap the tempo**, press *Load and play*, and tap on the beat 12 times or more (or type a BPM). Blocks follow a steady grid, not the actual drums, and you may need to nudge **Sync offset**. Needs internet and a video that allows embedding.

Only use songs you have the right to use. Downloading from YouTube can break its terms of service.

## Project structure

```
index.html           Game
server.py            Local server and optional YouTube helper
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
