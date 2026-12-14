#!/usr/bin/env python3
"""Builds the site: reads posts/*.md and writes finished pages to site/."""
import html
import re
import shutil
from datetime import date, datetime, timezone
from email.utils import format_datetime
from pathlib import Path

import markdown

# ---- Settings: edit these ----------------------------------------------
SITE_TITLE = "The Thoughts of Freddy"
TAGLINE = "Window to my mind"
# Fill this in once the site is live, to switch on the RSS feed, e.g.
# "https://yourname.github.io/book-blog". Leave empty to skip the feed.
SITE_URL = "https://a0070d.github.io/My-Folio"
# -------------------------------------------------------------------------

ROOT = Path(__file__).parent
POSTS, STATIC, OUT = ROOT / "posts", ROOT / "static", ROOT / "site"
esc = html.escape

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="style.css">
{feed}</head>
<body>
<main class="page">
{body}
</main>
</body>
</html>
"""


def parse(path):
    """Read a post: optional 'title:' and 'date:' lines between --- marks."""
    text = path.read_text(encoding="utf-8")
    meta = {}
    m = re.match(r"---\s*\r?\n(.*?)\r?\n---\s*\r?\n", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                meta[key.strip().lower()] = value.strip().strip("\"'")
        text = text[m.end():]
    try:
        when = date.fromisoformat(meta["date"])
    except (KeyError, ValueError):
        when = date.fromtimestamp(path.stat().st_mtime)
    return {
        "slug": path.stem,
        "title": meta.get("title") or path.stem.replace("-", " ").title(),
        "date": when,
        "text": text,
    }


def long_date(d):
    return f"{d.day} {d:%B %Y}"


def write(name, content):
    (OUT / name).write_text(content, encoding="utf-8")


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(STATIC, OUT)

    posts = [parse(p) for p in POSTS.glob("*.md") if not p.name.startswith("_")]
    posts.sort(key=lambda p: p["date"], reverse=True)

    feed_tag = ""
    if SITE_URL:
        feed_tag = (f'<link rel="alternate" type="application/rss+xml" '
                    f'title="{esc(SITE_TITLE)}" href="feed.xml">\n')

    md = markdown.Markdown(extensions=["smarty", "footnotes"])

    for i, p in enumerate(posts):
        md.reset()
        content = md.convert(p["text"])
        newer = posts[i - 1] if i > 0 else None
        older = posts[i + 1] if i + 1 < len(posts) else None
        earlier = (f'<a href="{older["slug"]}.html" rel="prev">Earlier</a>'
                   if older else "<span></span>")
        later = (f'<a href="{newer["slug"]}.html" rel="next">Later</a>'
                 if newer else "<span></span>")
        body = f"""<p class="back"><a href="index.html">{esc(SITE_TITLE)}</a></p>
<article>
<header>
<h1>{esc(p["title"])}</h1>
<p class="date">{long_date(p["date"])}</p>
</header>
{content}
</article>
<footer class="foot">
<nav>{earlier}<a href="index.html">Contents</a>{later}</nav>
<p class="folio">{len(posts) - i}</p>
</footer>"""
        write(f'{p["slug"]}.html',
              PAGE.format(title=f'{esc(p["title"])} - {esc(SITE_TITLE)}',
                          feed=feed_tag, body=body))

    if posts:
        rows = "\n".join(
            f'<li><a href="{p["slug"]}.html"><span class="t">{esc(p["title"])}</span>'
            f'<span class="lead"></span><span class="d">{long_date(p["date"])}</span></a></li>'
            for p in posts)
    else:
        rows = '<li class="empty">No pages written yet.</li>'
    body = f"""<header>
<h1>{esc(SITE_TITLE)}</h1>
<p class="tagline">{esc(TAGLINE)}</p>
</header>
<h2>Contents</h2>
<ul class="toc">
{rows}
</ul>"""
    write("index.html", PAGE.format(title=esc(SITE_TITLE), feed=feed_tag, body=body))

    if SITE_URL:
        base = SITE_URL.rstrip("/")
        items = "".join(
            f'<item><title>{esc(p["title"])}</title>'
            f'<link>{base}/{p["slug"]}.html</link>'
            f'<guid>{base}/{p["slug"]}.html</guid>'
            f'<pubDate>{format_datetime(datetime.combine(p["date"], datetime.min.time(), tzinfo=timezone.utc))}</pubDate>'
            f'</item>' for p in posts)
        write("feed.xml",
              '<?xml version="1.0" encoding="utf-8"?>'
              f'<rss version="2.0"><channel><title>{esc(SITE_TITLE)}</title>'
              f'<link>{base}/</link><description>{esc(TAGLINE)}</description>'
              f'{items}</channel></rss>')

    print(f"Built {len(posts)} post(s) into {OUT}")


if __name__ == "__main__":
    build()
