# Master Saber v0.15.0 (17 Dec 2026): current state
Offline webcam exercise game. Run start.bat (downloads lib/pose_landmarker_lite.task once, needs Python 3).
NOT yet tested with a camera or in a browser. Servers, multiplayer and online leaderboards are dropped.
Still left: kids/dance/yoga modes, calf raise, heel-lift tip.

Has: VRM avatar upload (see v0.12.0), 3D neon arena with bloom, arm-tracked sabers, camera window, skeleton avatar with form glow, 4 themes + color-blind colors,
Easy/Normal/Hard, auto difficulty, seated / low-impact / one-arm / mirrored modes, safety checklist, fall and out-of-frame pause,
warm-up + main + cool-down with breathing guide, MP3 import with auto beatmap and bot check, bundled songs (music/ + songs.json),
programs, stats + CSV + weekly goal, effort (RPE) question, result card, visual and text map editor, phone layout, Thai/English.

# Full patch notes (all versions)
## v0.1 (16 Dec 2026)
First playable build: index.html, start.bat.

## Next
1. Test with webcam; tune punch, squat, kick and lean thresholds
2. One Euro smoothing, latency calibration
3. MP3 import with auto beatmaps (plan 11A)
4. Safety checklist screen, seated and low-impact modes, stats history
5. More moves: uppercut, hook, side step, jumping jack

## v0.2
3D graphics, One Euro filter, safety checklist, seated/low-impact, longer sessions.

## Still missing from the plan
MP3 import and auto maps, uppercut/hook/side step/jumping jack and other moves, obstacles
beyond walls and duck bar, latency and reach calibration, form tips, fall detection,
saved stats and programs, extra modes, real music, phone layout/PWA, Thai text.

## v0.3
MP3 import with auto beatmap (3-band analysis, tempo, fatigue limits), moves: uppercut, double
punch, knee raise, clap, jumping jack, side step. Sync offset, beatmap download. Untested on camera.
Still missing: hook, lunge, holds, balance, twist, bombs, low bar, structure detection, stats, phone layout.

## v0.4
Hook, cross, lunge, one-leg balance, side bend, chest opener, jump and bombs (Hard), hold notes,
"Are you OK?" pause, step-back and knee tips, saved session stats. Untested on camera.

## Remaining for the full plan
A: latency + reach calibration, song structure detection, rest beats, map editor/regenerate
B: stats dashboard, programs, adaptive difficulty, zen/endless/one-arm modes
C: avatar, themes, real music, menus, gesture controls
D: phone layout, PWA, Thai/English

## v0.5 (stage 1)
Reach test, timing test (punch to beeps, saved), song sections (quiet/normal/loud), rest bars,
duck before loud sections, map variation number. Untested on camera.
Next: stage 2 (stats screen, programs, adaptive difficulty, zen/endless/one-arm).

## v0.6 (stage 2)
Stats screen, Quick break / Zen / Endless modes, one-arm option, auto difficulty, Q to end.
Untested on camera. Next: stage 3 (avatar, themes, menus, gesture controls, real music).

## v0.7 (stage 3)
Skeleton avatar, 4 themes, hand-hover menus, crossed-arms pause, generated music (bass, hats, melody).
Untested on camera. Next: stage 4 (phone layout, installable app, Thai/English), map editor.

## v0.8 (stage 4)
Phone layout, installable app files, wake lock, pause button, auto-pause, Thai/English (menu and
prompts; block labels stay English), load an edited beatmap.json. Untested.
Not done: visual map editor, recorded music, 2-player, leaderboards, TV pairing.

## v0.9 (16 Dec 2026)
FIX: detection for hook, cross, uppercut, double, knee, clap, jack, step, lunge, balance, bend, chest, jump and
bombs was unreachable code inside target(), so those moves were judged as leans. Moved into done().
NEW: form score (0-100) with avatar glow green/yellow/red and tips, bot check that thins maps a human could not
clear, hit windows widen on slow frame rates, "Take a break?" at 0 energy, breathing guide in cool-down,
weight input and MET-range calories, end-of-session effort (RPE) question with advice, programs (Desk break,
Morning wake-up, Cardio burn, Senior-friendly, Core & mobility), BPM override for beatless songs,
weekly 150 min goal and CSV export in stats. Untested on camera.
Left out: visual map editor, 2-player, online leaderboards, phone-to-TV pairing, bundled songs, extra moves
(press, lateral raise, side kick, butt kick, twist, wall-sit), ghost demos, kids/dance/yoga modes.

## v0.9.1
New moves: shoulder press, torso twist, side kick, butt kick, wall-sit. First-appearance hint for every move. Untested.

## v0.9.2
Color-blind colors, mirror left/right, text size, bundled songs (put files in music/ and list them in songs.json as [{"name":"Track","file":"track.mp3"}]), beatmap text editor on the results screen. Untested.

## v0.9.3
Dark-room warning in calibration, phone-warm reminder after 15 min, top 5 scores in stats, save result card (PNG, no video), Bluetooth recalibration note. Untested.

## v0.9.4 (offline)
three.js and MediaPipe now load from lib/ (no internet needed). start.bat downloads lib/pose_landmarker_lite.task once on first run; if curl fails, download that URL by hand into lib/. Needs Python 3 to serve localhost (camera access needs localhost, not file://).

## v0.9.5
Visual timeline map editor on the results screen (click to add/remove punches, text below for other types). Untested.

## v0.10.0 (UI)
AAA-style menu and HUD: glass panels over the live 3D arena, big Start button, toggle switches, grouped settings (Session, Music and timing, Display and access), framed energy bar and score pill, glowing safety check. Same controls and ids, no game logic changed. Untested.

## v0.10.1
Shows a clear message if the game files fail to load. Beatmap loader relabelled (optional, advanced).

## v0.10.2
FIX: import map and MediaPipe paths need ./ (bare 'lib/...' was rejected by the browser).

## v0.11.0
Timing: finer tempo search (0.05 BPM, stops beat drift over a whole song), 2x finer beat analysis, less smoothing lag, audio output latency compensation, Hit timing (ms) setting, [ and ] keys adjust it live. Player: solid 3D body (torso, limbs, head with visor, colored fists) that glows green/yellow/red by form; camera window is off by default (still shown during calibration). Untested.

## v0.12.0 (16 Dec 2026): VRM avatar
Menu > Display and access > "VRM avatar": pick a .vrm file (VRM 0.x or 1.0). It replaces the built-in body, is remembered on this device
(browser IndexedDB, never uploaded), and "Remove VRM" brings the built-in body back. "Avatar view": Behind you (default, like Beat Saber) or
Mirror (the model faces you and copies you like a mirror). Sabers, blocks and scoring are unchanged.
How it works: lib/vrm-avatar.js scales the model so its torso matches yours, then points each bone (spine, head roll/turn, upper/lower arm, hand,
upper/lower leg) along the tracked landmarks every frame. Depth is estimated from limb foreshortening, so punches and knee raises reach forward.
Fists are curled, feet kept flat, eyes blink, hair/skirt spring bones run. Seated mode sits the legs. The model glows red/yellow when form slips.
It is drawn after the bloom pass in its own light so bloom does not blow it out, and blocks in front of it still hide it.
New files: lib/vrm-avatar.js, lib/three-vrm.module.min.js (@pixiv/three-vrm 3.6.1, MIT), lib/three/examples/jsm/loaders/GLTFLoader.js and
utils/BufferGeometryUtils.js (three r160, to match the bundled build). All offline.
Tested in headless Chromium with a generated VRM and synthetic poses (upload, remember, remove, bad file, both views, Thai, occlusion).
NOT tested with a real webcam or a real character model. Limits: arms/legs follow direction, not exact hand position, so a model with very different
proportions can miss the tracked wrist by a little; no finger or body-twist tracking. Keep models under ~70k triangles (VRoid: use the optimize step).

## v0.13.0 (17 Dec 2026): new obstacles and moves
Obstacles: center pillar (lean or step either way; Normal and Hard), narrow gap (stay in the middle, penalty block like a bomb; Hard), low bar (hop over or step aside; Hard, becomes a pillar in low-impact or seated mode).
Obstacles always get at least 1.6 s of warning, and a hop is never placed right after a squat, lunge, wall sit or another hop.
Moves: lateral raise (straight arms out at shoulder height), arm circles (warm-up, needs real rotation: waving does not count), march in place, high knees (knee to about hip height),
shoulder rolls (cool-down), sit-to-stand (seated mode only, about once a minute and a half, with extra recovery time). Zen mode now rotates through the calm ones.
Detectors were checked with synthetic poses in headless Chromium; NOT yet tuned with a real camera (shoulder roll and arm circle thresholds are the most likely to need tuning).

## v0.14.0 (17 Dec 2026): form feedback
Chest-up tip when the torso folds forward in a squat, lunge or wall sit (front camera: shoulder-to-hip distance shrinks), also folded into the form score. The existing knee-cave tip stays.
Score now has the form bonus from plan 12.2 (up to +20% per hit). Form tip strictness follows difficulty (Easy gentle, Normal medium, Hard strict).
Left/right balance: shown on the result screen when each side has at least 8 judged moves and the gap is 12 points or more (gentle wording), saved per session, and summed on the My stats screen.
Checked with synthetic poses and the result/stats screens in headless Chromium; not tuned with a real camera. Heel-lift detection and the 'too fast with poor form' slow-down are still not done.

## v0.15.0 (17 Dec 2026): ghost demos
A translucent figure in its own small viewport (bottom-left, above the pause button) shows each move before its first block arrives, looping until that block passes.
It uses the same front view as the camera and the same colors as the game (red right fist, blue left), so you copy it like a mirror. 33 move and obstacle demos
(all new v0.13 moves and obstacles included); seated and low-impact conversions are shown as the converted move. Starts about 3 s before the new-move hint, once per move type per page load.
New 'Move demos' switch in the menu (on by default), Thai label added. The figure is drawn with simple 2-bone leg IK; knee lifts and kicks use hand-set knee positions because a front view cannot show a forward knee.
Checked in headless Chromium: all 33 poses rendered to a contact sheet, trigger timing simulated (appears, switches to the next new move, never repeats, respects the switch). Not tried on a phone screen yet.
