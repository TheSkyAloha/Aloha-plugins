#!/usr/bin/env python3
"""Sync mirrored plugins from GJY1026/coda-plugins and rebuild the index.

Packages use Coda's `.codaplugin` extension only (Jack 2026-12-22);
the single index is `coda-index.json`, shared by Aloha and Coda.

Own/retained plugins are never overwritten by upstream: aloha-channels
and youtube are ours; applemusic-cn and asmrgay are retained local
packages (GJY1026 does not carry them, so they no longer auto-update).
Mirrored plugins keep their upstream id/author/license notes verbatim;
only the download URL is rewritten to this repo.

Automatic pull chain (no Telegram secrets needed in this repo):
Telegram group -> @CodaXiaoZhuLiBot webhook -> GJY1026's Cloudflare
Worker -> repository_dispatch -> GJY1026/coda-plugins tg-ingest
Actions -> GJY1026 index.json -> this script, scheduled every
30 minutes in sync-upstream.yml. GJY1026/coda-plugins is the ONLY
upstream. The forked tg-ingest.yml in this repo is disabled: it has
no TG_BOT_TOKEN/TG_CHAT_ID/CF_* secrets and no Worker of its own,
and the bot's webhook points at GJY1026's Worker, not here.
"""
import argparse
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UPSTREAM_INDEX = "https://raw.githubusercontent.com/GJY1026/coda-plugins/main/index.json"
RAW_BASE = "https://raw.githubusercontent.com/TheSkyAloha/Aloha-plugins/main"
PLUGINS_DIR = ROOT / "plugins"
OWN_IDS = {"aloha-channels", "youtube", "applemusic-cn", "asmrgay"}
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
    e = dict(plugin); e.setdefault("size", (PLUGINS_DIR / f"{stem(plugin['id'])}.{ext}").stat().st_size)
    e["url"] = f"{RAW_BASE}/plugins/{stem(plugin['id'])}.{ext}?v={plugin['version']}"
    return e


def write_indexes(plugins):
    doc = {"name": "Aloha 插件源", "plugins": [entry_for(p, "codaplugin") for p in plugins]}
    (ROOT / "coda-index.json").write_text(
        json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def verify_local(plugins):
    bad = []
    for p in plugins:
        f = PLUGINS_DIR / f"{stem(p['id'])}.codaplugin"
        if not f.exists():
            bad.append(f"missing {f.name}")
            continue
        data = f.read_bytes()
        if sha256(data) != p["sha256"] or len(data) != p.get("size", len(data)):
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
    current = load_index("coda-index.json")["plugins"]
    own = [p for p in current if p["id"] in OWN_IDS]
    if args.offline:
        bad = verify_local(current)
        if bad:
            print("\n".join(bad), file=sys.stderr); return 1
        write_indexes(current)
        print(f"offline OK: {len(current)} plugins verified, index rebuilt")
        return 0
    mirrored = []
    for p in json.loads(fetch(UPSTREAM_INDEX))["plugins"]:
        if p["id"] not in OWN_IDS:
            mirrored.append(p)
            print(f"upstream {p['id']} {p['version']} <- GJY1026/coda-plugins")
    changed = []
    for p in mirrored:
        local = next((c for c in current if c["id"] == p["id"]), None)
        if local and local["version"] == p["version"] and local["sha256"] == p["sha256"]:
            continue
        data = fetch(p["url"])
        if sha256(data) != p["sha256"] or len(data) != p.get("size", len(data)):
            print(f"sha256/size mismatch for {p['id']}, aborting", file=sys.stderr); return 1
        PLUGINS_DIR.mkdir(exist_ok=True)
        (PLUGINS_DIR / f"{stem(p['id'])}.codaplugin").write_bytes(data)
        changed.append(f"{p['id']} {local['version'] if local else '-'} -> {p['version']}")
    plugins = own + mirrored
    bad = verify_local(plugins)
    if bad:
        print("\n".join(bad), file=sys.stderr); return 1
    write_indexes(plugins)
    print("changed: " + (", ".join(changed) if changed else "none"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
