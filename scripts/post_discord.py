#!/usr/bin/env python3
"""Post a new issue to Discord through a webhook. Usage: post_discord.py data/issues/NN.json
Needs env DISCORD_WEBHOOK_URL (a repository secret). Exits 0 quietly if it is missing."""
import json, os, sys, urllib.request

SITE = "https://youthstack.net"
url = os.environ.get("DISCORD_WEBHOOK_URL", "").strip()
if not url:
    print("DISCORD_WEBHOOK_URL is not set, skipping the Discord post.")
    sys.exit(0)

d = json.load(open(sys.argv[1], encoding="utf-8"))
nn = f"{int(d['number']):02d}"
cut = lambda s, n: s if len(s) <= n else s[: n - 3].rstrip() + "..."
payload = {
    "username": "YouthStack Weekly",
    "allowed_mentions": {"parse": []},
    "content": f"**New issue of YouthStack Weekly.** {cut(d['lede'], 300)}",
    "embeds": [{
        "title": f"Open issue {nn}",
        "url": f"{SITE}/issues/{nn}/",
        "description": "A short read for people who build things. Works on phone and desktop, no account needed.",
        "color": 16037402,
        "image": {"url": f"{SITE}/assets/banner-weekly-black.png"},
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
req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json", "User-Agent": "YouthStackWeekly/1.0"})
with urllib.request.urlopen(req, timeout=30) as r:
    print("Discord answered", r.status)
