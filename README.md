# Master Saber

A webcam motion-capture exercise rhythm game that runs in your browser. Blocks fly at you in time with the music, and you punch, kick, squat, lean and stretch to hit or dodge them. No controllers or headset.

> **Status: v0.17.0, early development.** Some features have been checked in headless Chromium with synthetic poses, but the game has not yet been tested or tuned with a real camera. Expect detection thresholds to need adjustment.

## Full version (easy download)

Open the **Full version** tab in the game's menu. It detects the device, gives a download button and 3 simple steps (Windows `start.bat`, Mac `start.command`, Linux `start.sh`). Phones and tablets use the same setup on a computer and open the `https://` address on the same Wi-Fi.

When a YouTube link cannot be downloaded from a hosted page, the game shows a **Get the full version** button that jumps to this tab.

The button downloads the GitHub zip of this repository (the repository must be public). To use another file, set `window.MS_FULL_URL` in `config.js`.

### On phones and tablets (no computer needed)

**Free music search:** the Music tab can search Openverse, Internet Archive and Audius from the browser (no key, no install, works on phones). Tap a result and it loads straight into the game. These are open and Creative Commons songs, not chart hits. Audius may need a free key: set `window.MS_AUDIUS_KEY` in `config.js`.

If a YouTube link cannot be downloaded, the game offers **Play through YouTube**: the song plays from YouTube and you tap the tempo (or pick an MP3 from the device). For automatic downloads on every device, put the address of a Cobalt-compatible service in `config.js` (`window.MS_COBALT`). The official cobalt.tools no longer serves YouTube, so use your own instance or one you trust. The game tries, in order: the local helper, your `MS_YT_SERVER`, `MS_COBALT`, public Piped services, then Play through YouTube.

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

## Using a YouTube link (link only)

Paste a link into **Music and timing > or a YouTube link**. The song downloads as soon as the link is pasted, a copy is saved to the device (switch it off with **Save a copy of the audio to this device**), and **Start game** analyzes it like an MP3. Nothing else is needed on the player's side.

A web page cannot download from YouTube by itself: YouTube blocks cross-site requests from browsers, so something with `yt-dlp` has to fetch the audio. That is `server.py`, and the game finds it automatically in this order:

1. **The server that served the page** (`python server.py`, or `start.bat`). Nothing to set.
2. **The address in `config.js`** (`window.MS_YT_SERVER`). Set it once if the game is on GitHub Pages and `server.py --public` runs somewhere else, such as a computer at home or a small host using the `Dockerfile`. Players then need nothing.
3. **The address typed in the menu** (stored in that browser).
4. **A helper on the same computer** (`http://localhost:8000`).
5. **Public Piped services**. They break often and may go against YouTube's terms.
6. **Last resort**: the song plays through the YouTube player and you tap the tempo (or type a BPM).

### Hosting it for other devices

```bash
python -m pip install "yt-dlp[default]"      # also install Node.js (or deno): YouTube needs a JavaScript runtime
MS_ORIGINS=https://YOURNAME.github.io python server.py --public
```

Public mode answers any address but only serves the game and `/yt-audio` (no library, upload or delete), allows 6 new downloads per address per 10 minutes (`MS_RATE`), and deletes cached audio after 6 hours. Put it behind HTTPS (a tunnel such as Cloudflare Tunnel, or your host's HTTPS) so a page on GitHub Pages can call it. A computer at home works best: YouTube often blocks cloud servers. The server updates `yt-dlp` itself, at most once an hour, when a download fails.

Only use songs you have the right to use. Downloading from YouTube can break its terms of service.

## Project structure

```
index.html           Game
server.py            Local server and YouTube helper (add --public to host it)
config.js            Address of the download server for hosted copies
Dockerfile           Hosts server.py in public mode
lib/                 MediaPipe, three.js, three-vrm and the avatar code
sw.js                Offline caching
manifest.webmanifest Installable app settings
start.bat            Windows launcher
start.command        Mac launcher (double-click)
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
