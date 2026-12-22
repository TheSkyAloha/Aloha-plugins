#!/usr/bin/env python3
"""Sync mirrored plugins from upstream into this repo and rebuild both indexes.

Own plugins (aloha-channels, youtube) are never overwritten by upstream:
upstream aloha-channels is a third-party build and must be diffed by hand
before adoption. The other 14 plugins keep their upstream id/author/license
notes verbatim; only the download URL is rewritten to this repo.
"""
import argparse
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UPSTREAM_INDEX = "https://raw.githubusercontent.com/meizijiu-18/coda-plugins/main/index.json"
RAW_BASE = "https://raw.githubusercontent.com/TheSkyAloha/Aloha-plugins/main"
PLUGINS_DIR = ROOT / "plugins"
OWN_IDS = {"aloha-channels", "youtube"}
# filename stem per plugin id (own Aloha音源 ships as official-source.*)
STEMS = {"aloha-channels": "official-source"}


def stem(plugin_id):
    return STEMS.get(plugin_id, plugin_id)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def load_index(name):
    path = ROOT / name
    if not path.exists():
        return {"name": "Aloha 插件源", "plugins": []}
    return json.loads(path.read_text(encoding="utf-8"))


def entry_for(plugin, ext):
    e = dict(plugin)
    e["url"] = f"{RAW_BASE}/plugins/{stem(plugin['id'])}.{ext}?v={plugin['version']}"
    return e


def write_indexes(plugins):
    for name, ext in (("index.json", "alohaPlugin"), ("coda-index.json", "codaplugin")):
        doc = {"name": "Aloha 插件源", "plugins": [entry_for(p, ext) for p in plugins]}
        (ROOT / name).write_text(
            json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )


def verify_local(plugins):
    bad = []
    for p in plugins:
        for ext in ("alohaPlugin", "codaplugin"):
            f = PLUGINS_DIR / f"{stem(p['id'])}.{ext}"
            if not f.exists():
                bad.append(f"missing {f.name}")
                continue
            data = f.read_bytes()
            if sha256(data) != p["sha256"] or len(data) != p["size"]:
                bad.append(f"mismatch {f.name}")
    return bad


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Aloha-plugins sync"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true",
                    help="only verify local packages and rebuild indexes, no network")
    args = ap.parse_args()

    current = load_index("index.json")["plugins"]
    own = [p for p in current if p["id"] in OWN_IDS]

    if args.offline:
        bad = verify_local(current)
        if bad:
            print("\n".join(bad), file=sys.stderr)
            return 1
        write_indexes(current)
        print(f"offline OK: {len(current)} plugins verified, indexes rebuilt")
        return 0

    upstream = json.loads(fetch(UPSTREAM_INDEX))["plugins"]
    mirrored = [p for p in upstream if p["id"] not in OWN_IDS]
    changed = []
    for p in mirrored:
        local = next((c for c in current if c["id"] == p["id"]), None)
        if local and local["version"] == p["version"] and local["sha256"] == p["sha256"]:
            continue
        data = fetch(p["url"])
        if sha256(data) != p["sha256"] or len(data) != p["size"]:
            print(f"sha256/size mismatch for {p['id']}, aborting", file=sys.stderr)
            return 1
        for ext in ("alohaPlugin", "codaplugin"):
            PLUGINS_DIR.mkdir(exist_ok=True)
            (PLUGINS_DIR / f"{stem(p['id'])}.{ext}").write_bytes(data)
        changed.append(f"{p['id']} {local['version'] if local else '-'} -> {p['version']}")

    plugins = own + mirrored
    bad = verify_local(plugins)
    if bad:
        print("\n".join(bad), file=sys.stderr)
        return 1
    write_indexes(plugins)
    print("changed: " + (", ".join(changed) if changed else "none"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
