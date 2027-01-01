#!/usr/bin/env python3
"""Build YouthStack Drop pages from data/issues/*.json.

Usage: python3 scripts/build.py
- Renders issues/NN/index.html for every data/issues/NN.json that has no page yet
  (issue 01 is a hand made page and is never overwritten).
- Rebuilds the archive page index.html at the repo root.
Never deletes any file.
"""
import json, glob, os, html, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://youthstack.net"
e = lambda x: html.escape(str(x), quote=True)


def css():
    return open(os.path.join(ROOT, "assets", "base.css"), encoding="utf-8").read()


LOCK = '''<a class="lock" href="/" aria-label="YouthStack, home page"><svg viewBox="0 0 100 87" aria-hidden="true" style="height:1.9em;width:auto"><g fill="#F4B61A" stroke="#F4B61A" stroke-width="1.6" stroke-linejoin="round"><polygon points="6.7,19.2 49.4,4.9 93.3,19.2 93.3,25.6 49.4,39.1 6.7,25.6"/><polygon points="6.7,38.5 16,33.6 49.4,44.2 84,34.4 93.3,37.4 93.3,47.4 49.4,60.9 6.7,47.4"/><polygon points="6.7,57.7 14.1,54.9 49.4,66 84.6,55.8 93.3,59 93.3,66 49.4,81.4 6.7,66.7"/></g></svg><img src="/assets/wordmark-dark.png" alt="YouthStack" width="142" height="28"></a>'''

SITE_HEADER = '''<header class="sitetop"><div class="sw"><a class="slogo" href="/" aria-label="YouthStack home"><svg viewBox="0 0 100 87" aria-hidden="true"><g fill="#F4B61A" stroke="#F4B61A" stroke-width="1.6" stroke-linejoin="round"><polygon points="6.7,19.2 49.4,4.9 93.3,19.2 93.3,25.6 49.4,39.1 6.7,25.6"/><polygon points="6.7,38.5 16,33.6 49.4,44.2 84,34.4 93.3,37.4 93.3,47.4 49.4,60.9 6.7,47.4"/><polygon points="6.7,57.7 14.1,54.9 49.4,66 84.6,55.8 93.3,59 93.3,66 49.4,81.4 6.7,66.7"/></g></svg>YouthStack</a><nav aria-label="Main"><a class="sl" href="/">Home</a><a class="sl" href="/builds/">Builds</a><a class="sl" href="/members/">Members</a><a class="sl" href="/guide/">Guide</a><a class="sl" href="/about/">About</a><a class="sl" href="/newsletter/" aria-current="page">Newsletter</a><a class="sbtn" href="/join/">Join the Discord</a></nav></div></header>'''

SITE_CSS = """
.sitetop{background:#0B0B0D;font-family:"IBM Plex Sans","Segoe UI",system-ui,sans-serif;font-size:17px;line-height:1.55;color:#ECEAE3}
.sitetop .sw{max-width:1120px;margin:0 auto;padding:10px 20px;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px}
.sitetop a{color:inherit}
.sitetop .slogo{display:flex;align-items:center;gap:10px;text-decoration:none;font:800 22px "Bricolage Grotesque","Segoe UI",system-ui,sans-serif;min-height:44px}
.sitetop .slogo svg{width:30px;height:26px}
.sitetop nav{display:flex;flex-wrap:wrap;align-items:center;gap:2px}
.sitetop nav a.sl{text-decoration:none;padding:10px 12px;min-height:44px;display:flex;align-items:center;position:relative;font-size:16px}
.sitetop nav a.sl:hover{color:#F4B61A}
.sitetop nav a.sl[aria-current=page]::after{content:"";position:absolute;left:12px;right:12px;bottom:6px;height:3px;background:#F4B61A;border-radius:2px}
.sitetop .sbtn{display:inline-flex;align-items:center;justify-content:center;min-height:44px;margin-left:6px;padding:10px 20px;border-radius:999px;font:600 16px "IBM Plex Sans","Segoe UI",system-ui,sans-serif;text-decoration:none;background:#F4B61A;color:#0B0B0D}
.sitetop .sbtn:hover{filter:brightness(1.1)}
.sitetop a:focus-visible{outline:3px solid #F4B61A;outline-offset:3px;border-radius:6px}
.mast .wrap{padding-top:14px}
"""

EXTRA_CSS = SITE_CSS + """
.stat-row{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:18px 0}
.stat-row .stat b{font-size:clamp(1.6rem,4vw,2.3rem)}
.srcs{font-size:14px;color:var(--muted);margin-top:12px}
.srcs a{margin-right:10px}
.about{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:22px 24px;margin:0 0 28px}
.about h2{font-size:1.5rem;margin-bottom:10px}
.about p+p{margin-top:10px}
.about ul{margin:10px 0 0;padding-left:20px}
.arch{display:grid;gap:14px}
.arch a.row{display:block;text-decoration:none;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px 20px}
.arch a.row:hover{border-color:var(--accent-text)}
.arch .meta{font-size:13px;font-weight:600;color:var(--accent-text);text-transform:uppercase;letter-spacing:.06em}
.arch .t{font-family:var(--font-display);font-weight:700;font-size:1.3rem;margin:4px 0}
.reads{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:14px}
.reads .card h3{font-family:var(--font-display);font-weight:700;font-size:1.2rem;margin:10px 0 2px}
.reads .by{font-size:14px;color:var(--muted);margin:0 0 10px}
.reads .lvl{font-size:13px;color:var(--muted);margin-top:10px}
@media (max-width:860px){.stat-row,.reads{grid-template-columns:1fr}}
"""

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="article">
<meta property="og:image" content="{img}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0B0B0D">
<link rel="icon" href="/assets/icon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=IBM+Plex+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<style>
{css}
{extra}
</style>
</head>
<body>
"""


def links(srcs):
    return '<p class="srcs">Sources: ' + " ".join(
        f'<a href="{e(s["url"])}" target="_blank" rel="noopener">{e(s["name"])}</a>' for s in srcs
    ) + "</p>"


def stats(items):
    if not items:
        return ""
    return '<div class="stat-row">' + "".join(
        f'<div class="stat"><b>{e(i["big"])}</b><span>{e(i["label"])}</span></div>' for i in items
    ) + "</div>"


def reading(items):
    """Optional section: up to three book or article picks (wealth, finance, brain)."""
    if not items:
        return ""
    cards = ""
    for it in items:
        link = (f'<p class="srcs"><a href="{e(it["url"])}" target="_blank" rel="noopener">More about it</a></p>'
                if it.get("url") else "")
        cards += (f'<article class="card"><span class="tag">{e(it["topic"])}</span>'
                  f'<h3>{e(it["title"])}</h3><p class="by">{e(it["author"])}, {e(it["year"])}</p>'
                  f'<p>{e(it["why"])}</p><p class="lvl">{e(it["level"])}</p>{link}</article>')
    return ('<section id="reading"><div class="sec-head"><span class="n">04</span><h2>Reading list</h2></div>'
            '<p class="sec-sub">Three picks: how money works, how to manage it, and how the human brain handles money and decisions. '
            'Real books you can find in a library or a bookshop. Our short take, not a review.</p>'
            f'<div class="reads">{cards}</div></section>')


def render_issue(d, draft=False):
    n = int(d["number"])
    nn = f"{n:02d}"
    h, r, inv = d["headline"], d["resource"], d["invention"]
    title = f"YouthStack Drop issue {nn}"
    out = HEAD.format(title=e(title), desc=e(d["lede"]), img=f"{SITE}/assets/banner-drop.png",
                      css=css(), extra=EXTRA_CSS)
    if draft:
        out = out.replace("<head>", '<head>\n<meta name="robots" content="noindex,nofollow">', 1)
    rnav = '<a href="#reading">Reading list</a>' if d.get("reading") else ""
    badge = '<span class="pill draft">Draft for approval</span>' if draft else '<a href="/newsletter/" style="color:#B8B6AE">All issues</a>'
    out += SITE_HEADER + f"""<header class="mast"><div class="wrap">
  <div class="topbar"><span class="brand">Issue {nn} · {e(d["date_label"])}</span>{badge}</div>
  <h1>YouthStack<br><span>Drop</span></h1>
  <p class="lede">{e(d["lede"])}</p>
  <nav class="nav" aria-label="Sections"><a href="#market">Market watch</a><a href="#resource">Free resource</a><a href="#invention">Invention</a>{rnav}<a href="#move">This week's move</a></nav>
</div></header>
<main class="wrap">
  <div class="brief">
    <div><b>Market watch</b><span>{e(h["title"])}</span></div>
    <div><b>Free resource</b><span>{e(r["title"])}</span></div>
    <div><b>Invention</b><span>{e(inv["title"])}</span></div>
  </div>
  <section id="market"><div class="sec-head"><span class="n">01</span><h2>{e(h["title"])}</h2></div>
    <div class="panel"><p>{e(h["summary"])}</p>{stats(h.get("stats", []))}
    <p class="note"><b>Our reading.</b> {e(h["takeaway"])}</p>{links(h["sources"])}</div></section>
  <section id="resource"><div class="sec-head"><span class="n">02</span><h2>{e(r["title"])}</h2></div>
    <article class="card"><span class="tag">{e(r["tag"])}</span><p>{e(r["summary"])}</p>
    <ul class="facts">{"".join(f'<li><span>{e(f["k"])}</span><span>{e(f["v"])}</span></li>' for f in r["facts"])}</ul>
    <p class="fit maybe">{e(r["age"])}</p>
    <a class="go" href="{e(r["url"])}" target="_blank" rel="noopener">{e(r["cta"])}</a></article></section>
  <section id="invention"><div class="sec-head"><span class="n">03</span><h2>{e(inv["title"])}</h2></div>
    <div class="panel"><p>{e(inv["summary"])}</p>{stats(inv.get("stats", []))}
    <p class="note"><b>Our reading.</b> {e(inv["takeaway"])}</p>{links(inv["sources"])}</div></section>
  {reading(d.get("reading"))}
  <section id="move"><div class="challenge"><div><h2>This week's move</h2>
    <p>Reading is the easy part. Do one small step and tell the server what you did.</p></div>
    <ol class="steps">{"".join(f'<li><b>Step {i+1}</b><span>{e(s)}</span></li>' for i, s in enumerate(d["move"]))}</ol></div></section>
  <section><div class="sources"><b>How this issue was made</b>
    <p style="margin-top:8px">This issue was prepared with the help of AI and reviewed by the YouthStack team before it went out. Some mistakes could still be left in it. Every fact links to a source, so please open the links and check them yourself. Nothing here is financial or medical advice.</p></div></section>
</main>
<footer><div class="wrap"><a href="/newsletter/">All issues</a> · <a href="/guide/">Guide</a> · YouthStack Drop, issue {nn}</div></footer>
</body></html>
"""
    return out


def render_archive(issues):
    rows = "".join(
        f'<a class="row" href="{e(i["href"])}"><span class="meta">Issue {e(i["nn"])} · {e(i["date_label"])}</span>'
        f'<div class="t">{e(i["headline"])}</div><span class="small">{e(i["lede"])}</span></a>'
        for i in issues
    )
    out = HEAD.format(title="YouthStack, a community for young builders and entrepreneurs", desc="YouthStack is a Discord community where young entrepreneurs talk about what they are building, learn, and find projects and people to work with. This is its newsletter, YouthStack Drop.",
                      img=f"{SITE}/assets/banner-drop.png", css=css(), extra=EXTRA_CSS)
    out += f"""<script type="application/ld+json">{{"@context":"https://schema.org","@graph":[{{"@type":"Organization","@id":"https://youthstack.net/#org","name":"YouthStack","url":"https://youthstack.net/","logo":"https://youthstack.net/assets/icon.svg","description":"A Discord community where young entrepreneurs talk about what they are building, learn, and find projects and people to work with.","sameAs":["https://github.com/BARGSS/youthstack-newsletter","https://discord.gg/MjGzgH5mXA"]}},{{"@type":"WebSite","@id":"https://youthstack.net/#site","name":"YouthStack","alternateName":"YouthStack Drop","url":"https://youthstack.net/","inLanguage":"en","publisher":{{"@id":"https://youthstack.net/#org"}}}}]}}</script>
{SITE_HEADER}<header class="mast"><div class="wrap"><h1>YouthStack<br><span>Drop</span></h1><p class="lede">Every issue, newest first. Nothing is ever removed.</p></div></header>
<main class="wrap"><section class="about" aria-labelledby="about-title"><h2 id="about-title">What is YouthStack?</h2>
<p>YouthStack is a Discord community where young entrepreneurs who are building something talk about what they are building. It is also a place to learn, to find projects, and to meet other young entrepreneurs to work with. Members share their work, help each other when they get stuck, and talk about learning with Claude Code and other AI tools.</p>
<p>The community speaks English and is meant to be international. The long term goal is a network of young entrepreneurs built around three ideas:</p>
<ul><li><strong>Build:</strong> make real projects and show them.</li><li><strong>Learn:</strong> pick up practical skills, from code to business basics.</li><li><strong>Connect:</strong> find people to work with.</li></ul>
<p><a href="https://discord.gg/MjGzgH5mXA">Join YouthStack on Discord</a></p>
<p>YouthStack Drop is the community newsletter. A new issue comes out every three days, with free resources, inventions, market news and a short reading list. Issues are prepared with the help of AI, and sources are linked in each one so you can check them.</p></section>
<section><div class="arch">{rows}</div></section></main>
<footer><div class="wrap"><a href="/guide/">Guide</a> · New issue every three days. Prepared with the help of AI, sources linked in each issue.</div></footer>
</body></html>
"""
    return out


def main():
    entries = [{
        "nn": "01", "date_label": "11 December 2026", "href": "issues/01/",
        "headline": "Free tools, a needle free glucose patch and the Cal AI story",
        "lede": "Startup School, Hack Club, GitHub Student Pack, Biolinq Shine and Cal AI.",
    }]
    for p in sorted(glob.glob(os.path.join(ROOT, "data", "issues", "*.json"))):
        d = json.load(open(p, encoding="utf-8"))
        nn = f"{int(d['number']):02d}"
        if nn == "01":
            continue
        outdir = os.path.join(ROOT, "issues", nn)
        outfile = os.path.join(outdir, "index.html")
        if not os.path.exists(outfile):
            os.makedirs(outdir, exist_ok=True)
            open(outfile, "w", encoding="utf-8").write(render_issue(d))
            print("built", outfile)
        entries.append({"nn": nn, "date_label": d["date_label"], "href": f"issues/{nn}/",
                        "headline": d["headline"]["title"], "lede": d["lede"]})
    for p in sorted(glob.glob(os.path.join(ROOT, "data", "drafts", "*.json"))):
        d = json.load(open(p, encoding="utf-8"))
        nn = f"{int(d['number']):02d}"
        outdir = os.path.join(ROOT, "drafts", nn)
        os.makedirs(outdir, exist_ok=True)
        open(os.path.join(outdir, "index.html"), "w", encoding="utf-8").write(render_issue(d, draft=True))
        print("built draft", outdir)
    entries.sort(key=lambda x: x["nn"], reverse=True)
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(render_archive(entries))
    print("archive rebuilt with", len(entries), "issues")


if __name__ == "__main__":
    sys.exit(main())
