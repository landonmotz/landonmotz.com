"""
Builds landonmotz.com.

Reads everything in content/, turns it into plain HTML pages in public/,
and copies static/ and images/ along with it. GitHub Actions runs this on
every change, then GitHub Pages publishes public/.

Run it yourself (optional):  pip install markdown pyyaml  then  python build.py
"""

import datetime as dt
import html
import math
import re
import shutil
from pathlib import Path

import markdown
import yaml

# ---------------------------------------------------------------------------
# Settings. Your name, intro and links live in content/site.yml instead,
# so you can change them from Pages CMS without touching code.
# ---------------------------------------------------------------------------
DOMAIN = "landonmotz.com"
HIDE_FROM_SEARCH_ENGINES = False   # True adds a noindex tag to every page
RECENT_POSTS_ON_HOME = 5
WORDS_PER_MINUTE = 230

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"
OUT = ROOT / "public"
SITE_URL = f"https://{DOMAIN}"

FONTS = (
    "https://fonts.googleapis.com/css2?"
    "family=Bricolage+Grotesque:opsz,wdth,wght@12..96,75..100,300..800"
    "&family=Literata:ital,opsz,wght@0,7..72,400..700;1,7..72,400..700"
    "&display=swap"
)

esc = html.escape


# ---------------------------------------------------------------------------
# Reading content
# ---------------------------------------------------------------------------
def read_markdown_file(path):
    """Split a .md file into its front matter (dict) and body (str)."""
    text = path.read_text(encoding="utf-8")
    meta, body = {}, text
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.S)
    if match:
        meta = yaml.safe_load(match.group(1)) or {}
        body = match.group(2)
    return meta, body


def to_date(value, fallback):
    """Accept 2026-12-08, '2026-12-08', or '2026-12-08T14:30'."""
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    if isinstance(value, str) and value.strip():
        try:
            return dt.date.fromisoformat(value.strip()[:10])
        except ValueError:
            print(f"  ! Couldn't read date '{value}', using {fallback}")
    return fallback


def slug_from(path):
    """2026-12-08-hello-world.md -> hello-world"""
    return re.sub(r"^\d{4}-\d{2}-\d{2}-", "", path.stem)


def render_md(text):
    return markdown.markdown(
        text, extensions=["extra", "sane_lists", "smarty"], output_format="html"
    )


def is_hidden(path, meta):
    return path.name.startswith("_") or bool(meta.get("draft"))


def load_collection(folder):
    items = []
    for path in sorted((CONTENT / folder).glob("*.md")):
        meta, body = read_markdown_file(path)
        if is_hidden(path, meta):
            print(f"  - skipped (draft): {folder}/{path.name}")
            continue
        if not meta.get("title"):
            print(f"  ! skipped (no title): {folder}/{path.name}")
            continue
        fallback = dt.date.fromtimestamp(path.stat().st_mtime)
        words = len(re.findall(r"\w+", body))
        items.append({
            **meta,
            "slug": slug_from(path),
            "date": to_date(meta.get("date"), fallback),
            "html": render_md(body),
            "minutes": max(1, math.ceil(words / WORDS_PER_MINUTE)),
        })
    items.sort(key=lambda i: (i["date"], i["title"]), reverse=True)
    return items


def load_site():
    data = yaml.safe_load((CONTENT / "site.yml").read_text(encoding="utf-8")) or {}
    data.setdefault("name", "Landon Motz")
    data.setdefault("tagline", "")
    data.setdefault("intro", "")
    data["links"] = [l for l in (data.get("links") or []) if l and l.get("url")]
    if data.get("email"):
        data["links"].append({"label": "Email", "url": f"mailto:{data['email']}"})
    return data


# ---------------------------------------------------------------------------
# Page pieces
# ---------------------------------------------------------------------------
def fmt_date(d, long=True):
    return d.strftime("%B %-d, %Y") if long else d.strftime("%b %-d")


def page(site, *, title, body, path="/", description="", image="", current="", body_class=""):
    full_title = site["name"] if title == site["name"] else f"{title} | {site['name']}"
    description = description or site["tagline"]
    share = image or "/static/share.png"
    share_url = share if share.startswith("http") else SITE_URL + share
    robots = '<meta name="robots" content="noindex">' if HIDE_FROM_SEARCH_ENGINES else ""

    def nav_link(href, label, key):
        here = ' aria-current="page"' if current == key else ""
        return f'<a href="{href}"{here}>{label}</a>'

    links = "".join(
        f'<li><a href="{esc(l["url"])}">{esc(l["label"])}</a></li>' for l in site["links"]
    )
    year = dt.date.today().year

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(description)}">
{robots}
<link rel="canonical" href="{SITE_URL}{path}">
<link rel="icon" href="/static/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/static/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="{esc(site['name'])}" href="/feed.xml">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{SITE_URL}{path}">
<meta property="og:image" content="{esc(share_url)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#E7EBE6" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#151B19" media="(prefers-color-scheme: dark)">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="/static/style.css">
</head>
<body class="{body_class}">
<a class="skip" href="#main">Skip to content</a>
<header class="masthead">
  <a class="home-link" href="/">{esc(site['name'])}</a>
  <nav aria-label="Main">
    {nav_link('/work/', 'Work', 'work')}
    {nav_link('/writing/', 'Writing', 'writing')}
    {nav_link('/about/', 'About', 'about')}
  </nav>
</header>
<main id="main">
{body}
</main>
<footer class="footer">
  <ul class="footer-links">{links}<li><a href="/feed.xml">RSS</a></li></ul>
  <p>&copy; {year} {esc(site['name'])}</p>
</footer>
</body>
</html>
"""


def work_row(item):
    role = f'<span class="work-role">{esc(str(item["role"]))}</span>' if item.get("role") else ""
    summary = f'<p class="work-summary">{esc(str(item["summary"]))}</p>' if item.get("summary") else ""
    return f"""<li class="work-item">
  <a href="/work/{item['slug']}/">
    <span class="work-title">{esc(item['title'])}</span>
    <span class="work-year">{item['date'].year}</span>
    {summary}
    {role}
  </a>
</li>"""


def post_row(item, long=False):
    return f"""<li class="post-item">
  <a href="/writing/{item['slug']}/">
    <time datetime="{item['date'].isoformat()}">{fmt_date(item['date'], long)}</time>
    <span class="post-title">{esc(item['title'])}</span>
  </a>
</li>"""


def empty(text):
    return f'<p class="empty">{text}</p>'


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------
def build_home(site, work, posts):
    first, _, last = site["name"].partition(" ")
    name_html = f"<span>{esc(first)}</span> <span>{esc(last)}</span>" if last else esc(first)
    work_html = "".join(work_row(w) for w in work) if work else empty("Projects will show up here.")
    recent = posts[:RECENT_POSTS_ON_HOME]
    posts_html = "".join(post_row(p) for p in recent) if recent else empty("Nothing written yet.")
    more = '<p class="more"><a href="/writing/">All writing</a></p>' if len(posts) > len(recent) else ""

    body = f"""
<section class="hero">
  <h1 class="hero-name">{name_html}</h1>
  <p class="hero-intro">{esc(site['intro'])}</p>
</section>
<section class="block" aria-labelledby="work-h">
  <h2 id="work-h" class="block-title">Selected work</h2>
  <ul class="work-list">{work_html}</ul>
</section>
<section class="block" aria-labelledby="writing-h">
  <h2 id="writing-h" class="block-title">Recent writing</h2>
  <ul class="post-list">{posts_html}</ul>
  {more}
</section>"""
    write("index.html", page(site, title=site["name"], body=body, body_class="is-home"))


def build_writing(site, posts):
    by_year = {}
    for p in posts:
        by_year.setdefault(p["date"].year, []).append(p)
    groups = "".join(
        f'<section class="year"><h2 class="year-label">{year}</h2>'
        f'<ul class="post-list">{"".join(post_row(p) for p in items)}</ul></section>'
        for year, items in by_year.items()
    ) or empty("Nothing written yet.")
    body = f'<header class="page-head"><h1>Writing</h1><p>Notes, logs and the occasional long read.</p></header>{groups}'
    write("writing/index.html", page(site, title="Writing", body=body, path="/writing/", current="writing"))

    for i, p in enumerate(posts):
        newer = posts[i - 1] if i > 0 else None
        older = posts[i + 1] if i + 1 < len(posts) else None
        pager = ""
        if newer or older:
            pager = '<nav class="pager" aria-label="More writing">'
            pager += f'<a class="older" href="/writing/{older["slug"]}/"><span>Older</span>{esc(older["title"])}</a>' if older else "<span></span>"
            pager += f'<a class="newer" href="/writing/{newer["slug"]}/"><span>Newer</span>{esc(newer["title"])}</a>' if newer else ""
            pager += "</nav>"
        tags = p.get("tags") or []
        tags_html = (
            '<p class="tags">Filed under ' + ", ".join(esc(str(t)) for t in tags) + "</p>"
            if tags else ""
        )
        body = f"""
<article class="entry">
  <header class="entry-head">
    <p class="entry-meta"><time datetime="{p['date'].isoformat()}">{fmt_date(p['date'])}</time><span>{p['minutes']} min read</span></p>
    <h1>{esc(p['title'])}</h1>
  </header>
  <div class="prose">{p['html']}</div>
  {tags_html}
</article>
{pager}"""
        write(
            f"writing/{p['slug']}/index.html",
            page(site, title=p["title"], body=body, path=f"/writing/{p['slug']}/",
                 description=str(p.get("summary") or ""), image=str(p.get("image") or ""),
                 current="writing"),
        )


def build_work(site, work):
    rows = "".join(work_row(w) for w in work) or empty("Projects will show up here.")
    body = f'<header class="page-head"><h1>Work</h1><p>Things I have built, fixed or run.</p></header><ul class="work-list">{rows}</ul>'
    write("work/index.html", page(site, title="Work", body=body, path="/work/", current="work"))

    for w in work:
        facts = []
        for label, key in (("Role", "role"), ("Year", None), ("Tools", "tools"), ("Link", "link")):
            if key is None:
                facts.append((label, str(w["date"].year)))
            elif w.get(key):
                value = str(w[key])
                if key == "link":
                    value = f'<a href="{esc(value)}">{esc(re.sub(r"^https?://", "", value).rstrip("/"))}</a>'
                else:
                    value = esc(value)
                facts.append((label, value))
        facts_html = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in facts)
        cover = ""
        if w.get("image"):
            cover = f'<figure class="cover"><img src="{esc(str(w["image"]))}" alt="{esc(str(w.get("image_alt") or ""))}"></figure>'
        summary = f'<p class="entry-dek">{esc(str(w["summary"]))}</p>' if w.get("summary") else ""
        body = f"""
<article class="entry entry-work">
  <header class="entry-head">
    <h1>{esc(w['title'])}</h1>
    {summary}
    <dl class="facts">{facts_html}</dl>
  </header>
  {cover}
  <div class="prose">{w['html']}</div>
</article>
<p class="back"><a href="/work/">All work</a></p>"""
        write(
            f"work/{w['slug']}/index.html",
            page(site, title=w["title"], body=body, path=f"/work/{w['slug']}/",
                 description=str(w.get("summary") or ""), image=str(w.get("image") or ""),
                 current="work"),
        )


def build_about(site):
    path = CONTENT / "pages" / "about.md"
    meta, text = read_markdown_file(path) if path.exists() else ({}, "")
    photo = ""
    if meta.get("photo"):
        photo = f'<img class="portrait" src="{esc(str(meta["photo"]))}" alt="{esc(site["name"])}">'
    body = f"""
<article class="entry entry-about">
  <header class="entry-head"><h1>{esc(str(meta.get('title') or 'About'))}</h1></header>
  {photo}
  <div class="prose">{render_md(text)}</div>
</article>"""
    write("about/index.html", page(site, title="About", body=body, path="/about/", current="about"))


def build_404(site):
    body = """
<section class="page-head lost">
  <h1>Page not found</h1>
  <p>That link doesn't go anywhere. Try the <a href="/">home page</a> or the <a href="/writing/">writing archive</a>.</p>
</section>"""
    write("404.html", page(site, title="Page not found", body=body, path="/404.html"))


def build_feed(site, posts):
    items = "".join(
        f"""<item>
<title>{esc(p['title'])}</title>
<link>{SITE_URL}/writing/{p['slug']}/</link>
<guid>{SITE_URL}/writing/{p['slug']}/</guid>
<pubDate>{dt.datetime.combine(p['date'], dt.time(12)).strftime('%a, %d %b %Y %H:%M:%S +0000')}</pubDate>
<description>{esc(p['html'])}</description>
</item>"""
        for p in posts[:20]
    )
    feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
<channel>
<title>{esc(site['name'])}</title>
<link>{SITE_URL}/</link>
<description>{esc(site['tagline'])}</description>
<language>en-us</language>
{items}
</channel>
</rss>
"""
    write("feed.xml", feed)


def build_sitemap(work, posts):
    urls = ["/", "/work/", "/writing/", "/about/"]
    urls += [f"/work/{w['slug']}/" for w in work] + [f"/writing/{p['slug']}/" for p in posts]
    body = "".join(f"<url><loc>{SITE_URL}{u}</loc></url>" for u in urls)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>\n')
    rules = "Disallow: /" if HIDE_FROM_SEARCH_ENGINES else "Allow: /"
    write("robots.txt", f"User-agent: *\n{rules}\nSitemap: {SITE_URL}/sitemap.xml\n")


# ---------------------------------------------------------------------------
def write(rel, text):
    target = OUT / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    for folder in ("static", "images"):
        if (ROOT / folder).exists():
            shutil.copytree(ROOT / folder, OUT / folder)

    site = load_site()
    work = load_collection("work")
    posts = load_collection("posts")

    build_home(site, work, posts)
    build_writing(site, posts)
    build_work(site, work)
    build_about(site)
    build_404(site)
    build_feed(site, posts)
    build_sitemap(work, posts)
    print(f"Built {len(work)} work pages and {len(posts)} posts into public/")


if __name__ == "__main__":
    main()
