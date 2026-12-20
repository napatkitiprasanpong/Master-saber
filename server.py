"""Local server for Master Saber, with a YouTube downloader and a shared song library.

Run:  python server.py     (start.bat does this on Windows)

Plain game files are served as before. In addition:
  /yt-ping              what this server can do (yt-dlp, mp3 conversion, https)
  /yt-audio?id=ID       downloads one YouTube video as MP3 with yt-dlp, on THIS computer,
                        saves it in songs/ and sends it to the game
  /api/songs            list of every song in the library (songs/)
  POST /api/upload?name=file.mp3   adds an audio file to the library
  DELETE /api/song?file=name       removes a song from the library

Every device on your home network (phone, tablet, other PC) can open this computer's address and
use the same library. The server only answers addresses on your own network (192.168.x.x, 10.x.x.x,
172.16-31.x.x) and this computer itself, so it is not reachable from the internet unless you forward
a port yourself. Do not do that.

Phones only allow the camera on secure pages, so the server also runs on https (port 8443) with a
certificate it makes for itself. The first time a phone opens the https address it shows a warning:
continue once, and the camera works.

PUBLIC MODE (so a game hosted on GitHub Pages, or any phone, needs nothing but the link):
  python server.py --public            (or set MS_PUBLIC=1)
  MS_ORIGINS=https://you.github.io     which sites may call it (default: any)
Public mode answers any address, but ONLY /yt-ping and /yt-audio (no library, upload or delete),
allows a few downloads per address per 10 minutes, and deletes cached audio after 6 hours.
Run it on a computer at home (a home address is rarely blocked by YouTube; cloud servers often are).

Only use videos you are allowed to download. Downloading from YouTube can go against its terms of
service, so this is meant for personal use.
"""
import collections, datetime, hashlib, http.server, ipaddress, json, mimetypes, os, re, shutil, socket, ssl, subprocess, sys, threading, time, urllib.parse

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
SONGS = os.path.join(ROOT, "songs")
OLD_CACHE = os.path.join(ROOT, ".ytcache")
CERTDIR = os.path.join(ROOT, ".cert")
INDEX = os.path.join(SONGS, "index.json")
os.makedirs(SONGS, exist_ok=True)
ID = re.compile(r"^[\w-]{11}$")
LOCK = threading.Lock()      # one download at a time
IDX_LOCK = threading.Lock()  # index.json writes
MAX_UPLOAD = 120 * 1024 * 1024
PUBLIC = "--public" in sys.argv or os.environ.get("MS_PUBLIC", "") not in ("", "0")
ORIGINS = [o.strip().rstrip("/") for o in os.environ.get("MS_ORIGINS", "*").split(",") if o.strip()]
RATE_MAX, RATE_WINDOW = int(os.environ.get("MS_RATE", "6")), 600   # downloads per address per 10 minutes (public mode)
KEEP_SECONDS = 6 * 3600                                           # public mode: cached audio lifetime
HITS = collections.defaultdict(list)
HITS_LOCK = threading.Lock()
UPGRADED = [0.0]
EXTS = {".mp3": "audio/mpeg", ".m4a": "audio/mp4", ".mp4": "audio/mp4", ".aac": "audio/aac", ".ogg": "audio/ogg",
        ".opus": "audio/ogg", ".webm": "audio/webm", ".wav": "audio/wav", ".flac": "audio/flac"}
for ext, mt in ((".mjs", "text/javascript"), (".wasm", "application/wasm"), (".webmanifest", "application/manifest+json"), *EXTS.items()):
    mimetypes.add_type(mt, ext)


# ---------- tools ----------
def ytdlp():
    try:
        import yt_dlp  # noqa: F401
        return [sys.executable, "-m", "yt_dlp"]
    except ImportError:
        exe = shutil.which("yt-dlp")
        return [exe] if exe else None


def pip_install(upgrade):
    """Install or update yt-dlp (with its YouTube challenge solver). Returns True when pip finished."""
    cmd = [sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-check"] + (["-U"] if upgrade else []) + ["yt-dlp[default]"]
    try:
        return subprocess.run(cmd, capture_output=True, timeout=240).returncode == 0
    except Exception:
        return False


def js_args():
    """Current yt-dlp needs a JavaScript runtime for YouTube. Only deno is on by default, so enable node/bun/quickjs when found."""
    if shutil.which("deno"):
        return []
    for name in ("node", "bun", "qjs"):
        exe = shutil.which(name)
        if exe:
            return ["--js-runtimes", ("quickjs" if name == "qjs" else name) + ":" + exe]
    return []


def ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


# ---------- library ----------
def read_index():
    try:
        with open(INDEX, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def meta_set(file, **kw):
    with IDX_LOCK:
        idx = read_index()
        idx.setdefault(file, {}).update(kw)
        tmp = INDEX + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(idx, f, ensure_ascii=False, indent=1)
        os.replace(tmp, INDEX)


def meta_del(file):
    with IDX_LOCK:
        idx = read_index()
        if idx.pop(file, None) is not None:
            with open(INDEX, "w", encoding="utf-8") as f:
                json.dump(idx, f, ensure_ascii=False, indent=1)


def songs():
    idx, out = read_index(), []
    for f in os.listdir(SONGS):
        p = os.path.join(SONGS, f)
        if os.path.splitext(f)[1].lower() in EXTS and os.path.isfile(p) and not f.endswith((".part", ".temp")):
            m = idx.get(f, {})
            out.append({"file": f, "title": m.get("title") or os.path.splitext(f)[0], "source": m.get("source", "file"),
                        "size": os.path.getsize(p), "added": os.path.getmtime(p)})
    return sorted(out, key=lambda x: -x["added"])


def cached(vid):
    for f in os.listdir(SONGS):
        if f.startswith(vid + ".") and os.path.splitext(f)[1].lower() in EXTS:
            return os.path.join(SONGS, f)
    return None


def migrate_old_cache():
    if os.path.isdir(OLD_CACHE):
        for f in os.listdir(OLD_CACHE):
            if os.path.splitext(f)[1].lower() in EXTS and not os.path.exists(os.path.join(SONGS, f)):
                shutil.move(os.path.join(OLD_CACHE, f), os.path.join(SONGS, f))
                meta_set(f, title=os.path.splitext(f)[0], source="youtube")


def run_ytdlp(cmd, vid, fmt):
    return subprocess.run(
        cmd + ["--no-playlist", "--no-warnings", "--no-simulate", "--match-filter", "duration<=600",
               "--retries", "3", "--socket-timeout", "20", "--remote-components", "ejs:github"] + js_args() + fmt +
        ["--print", "after_move:%(title)s", "-o", os.path.join(SONGS, "%(id)s.%(ext)s"), "--",
         "https://www.youtube.com/watch?v=" + vid],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)


def fetch(vid):
    hit = cached(vid)
    if hit:
        return hit
    if not ytdlp():
        pip_install(False)          # first use on a fresh computer: install it now, no manual step
    cmd = ytdlp()
    if not cmd:
        raise RuntimeError("yt-dlp could not be installed automatically. Run: python -m pip install yt-dlp")
    ff = ffmpeg()
    fmt = ["-x", "--audio-format", "mp3", "--audio-quality", "4", "--ffmpeg-location", ff] if ff else ["-f", "bestaudio[ext=m4a]/bestaudio"]
    with LOCK:  # a second request for the same video then hits the library
        hit = cached(vid)
        if hit:
            return hit
        r = run_ytdlp(cmd, vid, fmt)
        if not cached(vid) and time.time() - UPGRADED[0] > 3600:
            # YouTube changes often: update yt-dlp once an hour at most, then try again
            UPGRADED[0] = time.time()
            if pip_install(True):
                r = run_ytdlp(ytdlp() or cmd, vid, fmt)
    hit = cached(vid)
    if not hit:
        tail = (r.stderr or r.stdout or "").strip().splitlines()[-1:] or [""]
        raise RuntimeError("could not get the audio (video missing, private, age-limited, over 10 minutes, or blocked for this server). " + tail[0][:200])
    lines = [x.strip() for x in (r.stdout or "").splitlines() if x.strip()]
    meta_set(os.path.basename(hit), title=(lines[-1] if lines else vid)[:150], source="youtube", id=vid)
    return hit


def prune():
    """Public mode: do not keep other people's downloads."""
    now = time.time()
    for f in os.listdir(SONGS):
        p = os.path.join(SONGS, f)
        if os.path.isfile(p) and f != "index.json" and now - os.path.getmtime(p) > KEEP_SECONDS:
            try:
                os.remove(p)
                meta_del(f)
            except OSError:
                pass


def rate_ok(addr):
    if not PUBLIC:
        return True
    now = time.time()
    with HITS_LOCK:
        h = [t for t in HITS[addr] if now - t < RATE_WINDOW]
        ok = len(h) < RATE_MAX
        if ok:
            h.append(now)
        HITS[addr] = h
    return ok


def save_upload(name, rfile, length):
    stem, ext = os.path.splitext(os.path.basename(name))
    ext = ext.lower()
    if ext not in EXTS:
        raise ValueError("not an audio file (mp3, m4a, ogg, wav, flac, opus, aac, webm)")
    tmp = os.path.join(SONGS, "upload.%d.temp" % threading.get_ident())
    h, left = hashlib.sha1(), length
    with open(tmp, "wb") as f:
        while left > 0:
            chunk = rfile.read(min(1 << 20, left))
            if not chunk:
                break
            f.write(chunk)
            h.update(chunk)
            left -= len(chunk)
    if left:
        os.remove(tmp)
        raise ValueError("upload was cut off")
    fname = "u_%s%s" % (h.hexdigest()[:10], ext)
    os.replace(tmp, os.path.join(SONGS, fname))
    meta_set(fname, title=(stem or "Uploaded song")[:150], source="upload")
    return fname


# ---------- web ----------
def private(addr):
    try:
        ip = ipaddress.ip_address(addr.split("%")[0])
        if ip.version == 6 and ip.ipv4_mapped:
            ip = ip.ipv4_mapped
        return ip.is_private or ip.is_loopback or ip.is_link_local
    except ValueError:
        return False


class Handler(http.server.SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.0"

    def handle_one_request(self):
        if not PUBLIC and not private(self.client_address[0]):
            self.close_connection = True
            return
        super().handle_one_request()

    def cors(self):
        o = self.headers.get("Origin")
        if not o:
            return
        if "*" in ORIGINS or o.rstrip("/") in ORIGINS or (not PUBLIC and private(urllib.parse.urlparse(o).hostname or "")):
            self.send_header("Access-Control-Allow-Origin", "*" if "*" in ORIGINS else o)
            self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Expose-Headers", "X-Title, Content-Disposition")

    def do_OPTIONS(self):
        self.send_response(204)
        self.cors()
        self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        if self.headers.get("Access-Control-Request-Private-Network"):
            self.send_header("Access-Control-Allow-Private-Network", "true")
        self.send_header("Access-Control-Max-Age", "600")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def reply(self, code, body, ctype="text/plain; charset=utf-8", extra=None):
        data = body if isinstance(body, bytes) else body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.cors()
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def js(self, obj, code=200):
        self.reply(code, json.dumps(obj, ensure_ascii=False), "application/json; charset=utf-8")

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/yt-ping":
            return self.js({"ok": True, "ytdlp": True, "mp3": bool(ffmpeg()), "https": bool(HTTPS_PORT[0]), "public": PUBLIC})
        if u.path == "/api/songs":
            if PUBLIC:
                return self.reply(404, "not found")
            return self.js(songs())
        if u.path == "/yt-audio":
            vid = urllib.parse.parse_qs(u.query).get("id", [""])[0]
            if not ID.match(vid):
                return self.reply(400, "bad video id")
            if not cached(vid) and not rate_ok(self.client_address[0]):
                return self.reply(429, "too many downloads from this address, try again in a few minutes")
            try:
                path = fetch(vid)
            except Exception as e:  # shown to the player in the game
                return self.reply(502, str(e)[:300])
            with open(path, "rb") as f:
                data = f.read()
            title = (read_index().get(os.path.basename(path), {}).get("title") or vid)
            ext = os.path.splitext(path)[1].lower()
            return self.reply(200, data, EXTS.get(ext, "application/octet-stream"),
                              {"X-Title": urllib.parse.quote(title), "Content-Disposition": "attachment; filename*=UTF-8''" + urllib.parse.quote(title) + ext})
        return super().do_GET()

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        if PUBLIC or u.path != "/api/upload":
            return self.reply(404, "not found")
        name = urllib.parse.parse_qs(u.query).get("name", ["song.mp3"])[0]
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0 or n > MAX_UPLOAD:
            return self.reply(413, "file is empty or over %d MB" % (MAX_UPLOAD >> 20))
        try:
            fname = save_upload(name, self.rfile, n)
        except ValueError as e:
            return self.reply(400, str(e))
        self.js({"file": fname})

    def do_DELETE(self):
        u = urllib.parse.urlparse(self.path)
        f = os.path.basename(urllib.parse.parse_qs(u.query).get("file", [""])[0])
        p = os.path.join(SONGS, f)
        if PUBLIC or u.path != "/api/song" or not f or os.path.splitext(f)[1].lower() not in EXTS or not os.path.isfile(p):
            return self.reply(404, "not found")
        os.remove(p)
        meta_del(f)
        self.js({"ok": True})

    def log_message(self, fmt, *a):
        pass


# ---------- https with a self-made certificate ----------
def lan_ips():
    ips = set()
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("10.255.255.255", 1))
        ips.add(s.getsockname()[0])
        s.close()
    except OSError:
        pass
    try:
        ips.update(socket.gethostbyname_ex(socket.gethostname())[2])
    except OSError:
        pass
    return sorted(i for i in ips if not i.startswith("127."))


def make_cert(ips):
    os.makedirs(CERTDIR, exist_ok=True)
    crt, key, tag = (os.path.join(CERTDIR, n) for n in ("cert.pem", "key.pem", "ips.txt"))
    want = ",".join(ips)
    if os.path.exists(crt) and os.path.exists(key) and os.path.exists(tag) and open(tag).read() == want:
        return crt, key
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID
    k = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "Master Saber")])
    san = [x509.DNSName("localhost"), x509.IPAddress(ipaddress.ip_address("127.0.0.1"))] + [x509.IPAddress(ipaddress.ip_address(i)) for i in ips]
    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(k.public_key())
            .serial_number(x509.random_serial_number()).not_valid_before(now - datetime.timedelta(days=1))
            .not_valid_after(now + datetime.timedelta(days=800))
            .add_extension(x509.SubjectAlternativeName(san), False)
            .add_extension(x509.BasicConstraints(ca=False, path_length=None), True)
            .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), False)
            .sign(k, hashes.SHA256()))
    with open(key, "wb") as f:
        f.write(k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.TraditionalOpenSSL, serialization.NoEncryption()))
    with open(crt, "wb") as f:
        f.write(cert.public_bytes(serialization.Encoding.PEM))
    open(tag, "w").write(want)
    return crt, key


class TLSServer(http.server.ThreadingHTTPServer):
    ctx = None

    def finish_request(self, request, client_address):  # runs in the connection's own thread, so a slow handshake blocks nobody
        try:
            request = self.ctx.wrap_socket(request, server_side=True)
        except (ssl.SSLError, OSError):
            return
        try:
            super().finish_request(request, client_address)
        finally:
            try:
                request.close()
            except OSError:
                pass


HTTPS_PORT = [0]

if __name__ == "__main__":
    nums = [a for a in sys.argv[1:] if a.isdigit()]
    port = int(nums[0]) if nums else int(os.environ.get("PORT", "8000"))
    migrate_old_cache()
    if not ytdlp():
        print("Installing yt-dlp (first run only)...")
        pip_install(False)
    if PUBLIC:
        def _loop():
            while True:
                prune()
                time.sleep(1800)
        threading.Thread(target=_loop, daemon=True).start()
    ips = lan_ips()
    try:
        crt, key = make_cert(ips)
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.load_cert_chain(crt, key)
        TLSServer.ctx = ctx
        tls = TLSServer(("0.0.0.0", port + 443), Handler)
        HTTPS_PORT[0] = port + 443
        threading.Thread(target=tls.serve_forever, daemon=True).start()
    except ImportError:
        print("(For phones and tablets: python -m pip install cryptography, then restart. They need the https address.)")
    except OSError as e:
        print("https could not start:", e)
    srv = http.server.ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print("\nMaster Saber is running.")
    print("  This computer:    http://localhost:%d" % port)
    for ip in ips:
        if HTTPS_PORT[0]:
            print("  Phone / tablet:   https://%s:%d   (accept the certificate warning once)" % (ip, HTTPS_PORT[0]))
        print("  Same network:     http://%s:%d   (no camera on phones over plain http)" % (ip, port))
    print("  YouTube downloads: %s,  MP3 conversion: %s" % ("ready" if ytdlp() else "yt-dlp not installed", "ready" if ffmpeg() else "no ffmpeg (songs are saved as m4a)"))
    if not shutil.which("deno") and not js_args():
        print("  WARNING: no JavaScript runtime found. YouTube needs one: install Node.js from https://nodejs.org, then restart.")
    print("  Library folder:   %s" % SONGS)
    print("  Mode:             %s\n" % ("PUBLIC (any address, YouTube downloads only)" if PUBLIC else "home network only"))
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
