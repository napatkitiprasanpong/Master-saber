// Set this ONCE if the game is hosted somewhere other than your own server.py (for example GitHub Pages).
// Put the address of the computer running:  python server.py --public
// Players then only paste a YouTube link. Leave it empty when server.py serves the game itself.
window.MS_YT_SERVER = "";

// Where the "Full version" button downloads from. Leave empty to use the GitHub zip of this project.
// Must be a public link that works for everyone (a release asset or a file on your own site).
window.MS_FULL_URL = "";

// Optional: Cobalt-compatible download services (https://github.com/imputnet/cobalt). Used by every device, so phones can
// download YouTube audio with nothing installed. The official cobalt.tools no longer serves YouTube, so use your own or a
// trusted instance (see cobalt.directory). Example: window.MS_COBALT = ["https://cobalt.example.com"];
// If an instance needs a key, set window.MS_COBALT_KEY (anyone can read it on a public page, so only use a key meant for sharing).
window.MS_COBALT = [];
window.MS_COBALT_KEY = "";

// Optional: an Audius API key (free at api.audius.co/plans) if Audius search asks for one.
window.MS_AUDIUS_KEY = "";
