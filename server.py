"""Local server for Master Saber, with an optional YouTube helper.

Run:  python server.py     (start.bat does this on Windows)

Plain game files are served as before. In addition:
  /yt-ping            tells the page whether yt-dlp is available
  /yt-audio?id=ID     fetches the audio of one YouTube video, on THIS computer,
                      so the game can build a beatmap from it (cached in .ytcache/)

The server only listens on 127.0.0.1, so nobody else on your network can use it.
Only use videos you are allowed to download. Downloading from YouTube can go
against its terms of service, so this is meant for personal use.
"""
import http.server, json, mimetypes, os, re, shutil, subprocess, sys, threading, urllib.parse

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
CACHE = os.path.join(ROOT, ".ytcache")
os.makedirs(CACHE, exist_ok=True)
ID = re.compile(r"^[\w-]{11}$")
LOCK = threading.Lock()
for ext, mt in ((".mjs", "text/javascript"), (".wasm", "application/wasm"), (".webmanifest", "application/manifest+json")):
    mimetypes.add_type(mt, ext)
AUDIO = {".m4a": "audio/mp4", ".mp4": "audio/mp4", ".webm": "audio/webm", ".opus": "audio/ogg", ".ogg": "audio/ogg", ".mp3": "audio/mpeg"}


def ytdlp():
    try:
        import yt_dlp  # noqa: F401
        return [sys.executable, "-m", "yt_dlp"]
    except ImportError:
        exe = shutil.which("yt-dlp")
        return [exe] if exe else None


def cached(vid):
    for f in os.listdir(CACHE):
        if f.startswith(vid + ".") and not f.endswith((".part", ".ytdl", ".temp")):
            return os.path.join(CACHE, f)
    return None


def fetch(vid):
    hit = cached(vid)
    if hit:
        return hit
    cmd = ytdlp()
    if not cmd:
        raise RuntimeError("yt-dlp is not installed. Run: python -m pip install yt-dlp")
    with LOCK:  # one download at a time; a second request for the same video then hits the cache
        hit = cached(vid)
        if hit:
            return hit
        r = subprocess.run(
            cmd + ["--no-playlist", "--no-warnings", "-f", "bestaudio[ext=m4a]/bestaudio",
                   "--match-filter", "duration<=600",
                   "-o", os.path.join(CACHE, "%(id)s.%(ext)s"), "--",
                   "https://www.youtube.com/watch?v=" + vid],
            capture_output=True, text=True, timeout=240)
    hit = cached(vid)
    if not hit:
        tail = (r.stderr or r.stdout or "").strip().splitlines()[-1:] or [""]
        raise RuntimeError("could not get the audio (video missing, private, or over 10 minutes). " + tail[0][:160])
    return hit


class Handler(http.server.SimpleHTTPRequestHandler):
    def reply(self, code, body, ctype="text/plain; charset=utf-8"):
        data = body if isinstance(body, bytes) else body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/yt-ping":
            return self.reply(200, json.dumps({"ok": True, "ytdlp": bool(ytdlp())}), "application/json")
        if u.path == "/yt-audio":
            vid = urllib.parse.parse_qs(u.query).get("id", [""])[0]
            if not ID.match(vid):
                return self.reply(400, "bad video id")
            try:
                path = fetch(vid)
            except Exception as e:  # shown to the player in the game
                return self.reply(502, str(e)[:300])
            with open(path, "rb") as f:
                data = f.read()
            return self.reply(200, data, AUDIO.get(os.path.splitext(path)[1].lower(), "application/octet-stream"))
        return super().do_GET()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print("Master Saber: http://localhost:%d   (YouTube helper: %s)" % (port, "ready" if ytdlp() else "yt-dlp not installed"))
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
