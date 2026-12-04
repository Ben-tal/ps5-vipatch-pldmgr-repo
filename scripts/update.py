#!/usr/bin/env python3
"""Refresh payloads.json from the latest ZiZc3/VI-Patch GitHub release."""
import hashlib, json, os, sys, urllib.request

UPSTREAM = "ZiZc3/VI-Patch"
ASSET = "vi-patch.elf"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "payloads.json")

def get(url, accept="application/vnd.github+json"):
    req = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": "pldmgr-catalog-updater"})
    tok = os.environ.get("GITHUB_TOKEN")
    if tok and "api.github.com" in url:
        req.add_header("Authorization", f"Bearer {tok}")
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()

rel = json.loads(get(f"https://api.github.com/repos/{UPSTREAM}/releases/latest"))
asset = next(a for a in rel["assets"] if a["name"] == ASSET)
url = asset["browser_download_url"]
data = get(url, "application/octet-stream")
if len(data) != asset["size"] or data[:4] != b"\x7fELF":
    sys.exit("download does not look like the release ELF")
catalog = {
    "name": "VI-Patch (GTA VI)",
    "payloads": [{
        "id": "vi-patch",
        "name": "VI-Patch",
        "filename": f"vi-patch_{rel['tag_name']}.elf",
        "url": url,
        "version": rel["tag_name"],
        "last_update": rel["published_at"][:10],
        "checksum": hashlib.sha256(data).hexdigest(),
        "category": "Games",
        "author": "ZiZc3",
        "description": "GTA VI (PPSA38500) patches: 60/40 FPS, 120 Hz, weather fix, FOV, gyro aim, freecam, custom radio and more. Config: /data/vi-patch/vipatch.txt or the in-game VI-PATCH tab. Don't combine with the VI-Patch XML.",
        "source": f"https://github.com/{UPSTREAM}/releases",
        "details_url": f"https://raw.githubusercontent.com/{UPSTREAM}/main/README.md",
    }],
}
new = json.dumps(catalog, indent=2) + "\n"
old = open(OUT).read() if os.path.exists(OUT) else ""
if new != old:
    open(OUT, "w").write(new)
    print("updated to", rel["tag_name"])
else:
    print("unchanged", rel["tag_name"])
