#!/usr/bin/env python3
"""Refresh payloads.json from the latest upstream GitHub releases."""
import hashlib, json, os, sys, urllib.request

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "payloads.json")
PAYLOADS = [
    {
        "upstream": "ZiZc3/VI-Patch", "asset": "vi-patch.elf", "id": "vi-patch", "name": "VI-Patch",
        "author": "ZiZc3", "category": "Games",
        "description": "GTA VI (PPSA38500) patches: weather fix, FOV, gyro aim, freecam, custom radio and more. "
                       "Config: /data/vi-patch/vipatch.txt or the in-game VI-PATCH tab. Don't combine with the VI-Patch XML.",
    },
    {
        "upstream": "Lilpez/LPZ-Framegen", "asset": "lpz_framegen.elf", "id": "lpz-framegen", "name": "LPZ Framegen",
        "author": "Lilpez", "category": "Games",
        "description": "GTA VI frame generation for base PS5: locked 30 -> 60 FPS (MihawkGen). Works with VI-Patch "
                       "(keep its 60 FPS / 120 Hz / 1080p off). Menu: hold L1+R1+Right or http://<PS5 IP>:7979.",
    },
]

def get(url, accept="application/vnd.github+json"):
    req = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": "pldmgr-catalog-updater"})
    tok = os.environ.get("GITHUB_TOKEN")
    if tok and "api.github.com" in url:
        req.add_header("Authorization", f"Bearer {tok}")
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()

items = []
for p in PAYLOADS:
    rel = json.loads(get(f"https://api.github.com/repos/{p['upstream']}/releases/latest"))
    asset = next(a for a in rel["assets"] if a["name"] == p["asset"])
    data = get(asset["browser_download_url"], "application/octet-stream")
    if len(data) != asset["size"] or data[:4] != b"\x7fELF":
        sys.exit(f"{p['id']}: download does not look like the release ELF")
    stem = p["asset"].rsplit(".", 1)[0]
    items.append({
        "id": p["id"], "name": p["name"],
        "filename": f"{stem}_{rel['tag_name']}.elf",
        "url": asset["browser_download_url"],
        "version": rel["tag_name"],
        "last_update": rel["published_at"][:10],
        "checksum": hashlib.sha256(data).hexdigest(),
        "category": p["category"], "author": p["author"], "description": p["description"],
        "source": f"https://github.com/{p['upstream']}/releases",
        "details_url": f"https://raw.githubusercontent.com/{p['upstream']}/HEAD/README.md",
    })
    print(p["id"], rel["tag_name"])

new = json.dumps({"name": "GTA VI payloads (VI-Patch + LPZ Framegen)", "payloads": items}, indent=2) + "\n"
old = open(OUT).read() if os.path.exists(OUT) else ""
if new != old:
    open(OUT, "w").write(new)
    print("payloads.json updated")
else:
    print("unchanged")
