#!/usr/bin/env python3
"""Post a new issue to Discord through a webhook. Usage: post_discord.py data/issues/NN.json
Needs env DISCORD_WEBHOOK_URL (a repository secret). Exits 0 quietly if it is missing.

Edit mode: post_discord.py data/issues/NN.json --edit MESSAGE_ID
Rewrites one existing message of this webhook with the current banner, name and text. An edit does not notify anyone.
The webhook URL is never printed."""
import json, os, re, sys, urllib.request, urllib.error

SITE = "https://youthstack.net"
url = os.environ.get("DISCORD_WEBHOOK_URL", "").strip()
if not url:
    print("DISCORD_WEBHOOK_URL is not set, skipping the Discord post.")
    sys.exit(0)

d = json.load(open(sys.argv[1], encoding="utf-8"))
nn = f"{int(d['number']):02d}"
cut = lambda s, n: s if len(s) <= n else s[: n - 3].rstrip() + "..."
payload = {
    "username": "YouthStack Drop",
    "allowed_mentions": {"parse": []},
    "content": f"**New issue of YouthStack Drop.** {cut(d['lede'], 300)}",
    "embeds": [{
        "title": f"Open issue {nn}",
        "url": f"{SITE}/issues/{nn}/",
        "description": "A short read for people who build things. Works on phone and desktop, no account needed.",
        "color": 16037402,
        "image": {"url": f"{SITE}/assets/banner-drop.png"},
        "fields": [
            {"name": "Market watch", "value": cut(d["headline"]["title"], 1000), "inline": True},
            {"name": "Free resource", "value": cut(d["resource"]["title"], 1000), "inline": True},
            {"name": "Invention", "value": cut(d["invention"]["title"], 1000), "inline": True},
            *([{"name": "Reading list", "value": cut(" | ".join(f'{r["title"]} ({r["author"]})' for r in d["reading"]), 1000), "inline": False}] if d.get("reading") else []),
            {"name": "This week's move", "value": cut(d["move"][0], 1000), "inline": False},
        ],
        "footer": {"text": "Prepared with AI and reviewed by the YouthStack team. Some mistakes could still be left. Sources are linked, check them yourself."},
    }],
}
edit_id = None
if len(sys.argv) > 2:
    if len(sys.argv) != 4 or sys.argv[2] != "--edit" or not re.fullmatch(r"\d{15,25}", sys.argv[3]):
        print("Usage: post_discord.py data/issues/NN.json [--edit MESSAGE_ID]")
        sys.exit(1)
    edit_id = sys.argv[3]

base = url.split("?")[0].rstrip("/")
if edit_id:
    target, method = f"{base}/messages/{edit_id}", "PATCH"
    payload.pop("username", None)
else:
    target, method = f"{base}?wait=true", "POST"
req = urllib.request.Request(target, data=json.dumps(payload).encode(), method=method, headers={"Content-Type": "application/json", "User-Agent": "YouthStackDrop/1.0"})
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.loads(r.read() or b"{}")
        print("Discord answered", r.status, "message id", body.get("id", "unknown"))
except urllib.error.HTTPError as err:
    print("Discord refused the request, HTTP", err.code)
    sys.exit(1)
