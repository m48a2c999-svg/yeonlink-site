#!/usr/bin/env python3
"""Static blog builder shared by bombata.kr, riamenorca.kr and yeonlink.com.

Reads   blog/config.json  and  blog/posts/*.md  (front matter + light markdown)
Writes  blog/<slug>/index.html, blog/index.html, blog/feed.xml and adds blog
URLs to sitemap.xml.  No third-party packages, so a fresh session can run it.

Front matter (between --- lines):
  title: ...            (required)
  date: 2026-12-18      (required, KST date; posts dated in the future are skipped)
  description: ...      (required, 1-2 sentences, used for meta + list)
  tags: a, b, c
  image: /img/x.jpg     (optional, site-relative or absolute URL)
  slug: custom-slug     (optional, default = file name without .md)
Usage:  python3 tools/blog_build.py            (run from the repo root)
"""
import datetime, html, json, os, re, sys

ROOT = os.getcwd()
BLOG = os.path.join(ROOT, "blog")
CFG = json.load(open(os.path.join(BLOG, "config.json"), encoding="utf-8"))
BASE = CFG["base_url"].rstrip("/")
P = re.sub(r"^https?://[^/]+", "", BASE)  # path prefix when the site lives in a subfolder
TODAY = (datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))).date()


def esc(s):
    return html.escape(s or "", quote=True)


def inline(s):
    s = esc(s)
    s = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", r'<img src="\2" alt="\1" loading="lazy">', s)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return s


def md(text):
    out, para, lst, ltype = [], [], [], None

    def flush():
        nonlocal para, lst, ltype
        if para:
            out.append("<p>" + "<br>".join(inline(x) for x in para) + "</p>")
            para = []
        if lst:
            out.append(f"<{ltype}>" + "".join(f"<li>{inline(x)}</li>" for x in lst) + f"</{ltype}>")
            lst, ltype = [], None

    for line in text.splitlines():
        s = line.rstrip()
        if not s.strip():
            flush(); continue
        if s.strip() == "---":
            flush(); out.append("<hr>"); continue
        m = re.match(r"^(#{2,4})\s+(.*)", s)
        if m:
            flush(); n = len(m.group(1)); out.append(f"<h{n}>{inline(m.group(2))}</h{n}>"); continue
        m = re.match(r"^\s*[-*]\s+(.*)", s)
        if m:
            if para: flush()
            if ltype not in (None, "ul"): flush()
            ltype = "ul"; lst.append(m.group(1)); continue
        m = re.match(r"^\s*\d+[.)]\s+(.*)", s)
        if m:
            if para: flush()
            if ltype not in (None, "ol"): flush()
            ltype = "ol"; lst.append(m.group(1)); continue
        if s.startswith("> "):
            flush(); out.append(f"<blockquote>{inline(s[2:])}</blockquote>"); continue
        if lst: flush()
        para.append(s.strip())
    flush()
    return "\n".join(out)


def parse(path):
    raw = open(path, encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
    if not m:
        sys.exit(f"front matter missing: {path}")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1); meta[k.strip()] = v.strip()
    for k in ("title", "date", "description"):
        if not meta.get(k):
            sys.exit(f"{k} missing: {path}")
    meta["slug"] = meta.get("slug") or os.path.splitext(os.path.basename(path))[0]
    meta["tags"] = [t.strip() for t in meta.get("tags", "").split(",") if t.strip()]
    meta["body"] = m.group(2)
    meta["dt"] = datetime.date.fromisoformat(meta["date"])
    return meta


def enc(p):
    u = absu(p.get("image")); ext = u.split("?")[0].rsplit(".", 1)[-1].lower()
    t = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "webp": "image/webp"}.get(ext, "image/jpeg")
    return f'<enclosure url="{esc(u)}" type="{t}" length="0"/>'


def absu(u):
    if not u: return BASE + CFG.get("default_image", "")
    return u if u.startswith("http") else BASE + "/" + u.lstrip("/")


CSS = """
:root{--bg:%(bg)s;--ink:%(ink)s;--mute:%(mute)s;--line:%(line)s;--accent:%(accent)s}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font-family:%(font)s;line-height:1.85;-webkit-font-smoothing:antialiased;word-break:keep-all}
a{color:var(--accent)}header.bh{border-bottom:1px solid var(--line);padding:18px 24px;display:flex;justify-content:space-between;align-items:center;gap:16px}
header.bh a{text-decoration:none;color:var(--ink);font-weight:600;letter-spacing:.02em}header.bh nav a{font-weight:500;margin-left:18px;font-size:14px;color:var(--mute)}
main{max-width:760px;margin:0 auto;padding:48px 24px 80px}h1{font-family:%(display)s;font-size:clamp(28px,4.4vw,40px);line-height:1.3;margin:.2em 0 .4em}
h2{font-size:22px;margin:2em 0 .6em;line-height:1.4}h3{font-size:18px;margin:1.6em 0 .4em}p{margin:0 0 1.15em;font-size:17px}
li{font-size:17px;margin:.25em 0}hr{border:0;border-top:1px solid var(--line);margin:3em 0}img{max-width:100%%;height:auto;border-radius:6px}blockquote{margin:1.4em 0;padding:.2em 1.1em;border-left:3px solid var(--accent);color:var(--mute)}
.meta{color:var(--mute);font-size:14px}.tags span{display:inline-block;border:1px solid var(--line);border-radius:99px;padding:2px 10px;margin:0 6px 6px 0;font-size:13px;color:var(--mute)}
.cta{margin:48px 0 0;padding:22px 24px;border:1px solid var(--line);border-radius:10px;background:rgba(255,255,255,.55)}
.cta a.btn{display:inline-block;margin-top:8px;background:var(--ink);color:var(--bg);padding:10px 18px;border-radius:99px;text-decoration:none;font-weight:600;font-size:15px}
ul.list{list-style:none;padding:0}ul.list li{border-bottom:1px solid var(--line);padding:22px 0}ul.list a.t{font-size:20px;font-weight:600;text-decoration:none;color:var(--ink)}
ul.list p{margin:.3em 0 0;font-size:15px;color:var(--mute)}footer{border-top:1px solid var(--line);padding:28px 24px;text-align:center;color:var(--mute);font-size:13px}
.share{display:flex;flex-wrap:wrap;gap:8px;margin:28px 0 8px;align-items:center}.share b{font-size:14px;margin-right:4px}
.share a,.share button{border:1px solid var(--line);background:transparent;border-radius:99px;padding:7px 14px;font:600 13px inherit;color:var(--ink);text-decoration:none;cursor:pointer}
.share a:hover,.share button:hover{border-color:var(--ink)}
"""


def fit_title(main, suffix, limit=40):
    """Naver Search Advisor: titles over 40 chars are flagged; drop the site suffix if needed."""
    t = f"{main} | {suffix}"
    return t if len(t) <= limit else main


def short_desc(desc, limit=80):
    """Naver Search Advisor: descriptions over 80 chars are flagged; cut at a word boundary."""
    if len(desc) <= limit:
        return desc
    cut = desc[:limit - 1]
    if " " in cut:
        cut = cut[:cut.rfind(" ")]
    return cut.rstrip(" ,.·—-") + "…"


def page(title, desc, canonical, body, image=None, jsonld=None, ptype="website"):
    c = CFG
    desc = short_desc(desc)
    css = CSS % c["theme"]
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    nav = "".join(f'<a href="{esc(u)}">{esc(t)}</a>' for t, u in c.get("nav", []))
    return f"""<!DOCTYPE html>
<html lang="{c.get('lang','ko')}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canonical)}">
<link rel="alternate" type="application/rss+xml" title="{esc(c['blog_title'])}" href="{BASE}/blog/feed.xml">
<meta property="og:type" content="{ptype}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:image" content="{esc(absu(image))}">
<meta property="og:site_name" content="{esc(c['site_name'])}">
<meta name="twitter:card" content="summary_large_image">
{c.get('head_extra','')}
<style>{css}</style>
{ld}
</head>
<body>
<header class="bh"><a href="{P}/">{esc(c['site_name'])}</a><nav><a href="{P}/blog/">{esc(c.get('blog_nav','블로그'))}</a>{nav}</nav></header>
<main>
{body}
</main>
<footer>{c.get('footer','')}</footer>
</body>
</html>
"""


def share(url, title):
    from urllib.parse import quote
    u, t = quote(url, safe=""), quote(title, safe="")
    return ('<div class="share"><b>공유하기 · Share</b>'
            f'<button type="button" onclick="if(navigator.share){{navigator.share({{title:document.title,url:location.href}}).catch(()=>{{}})}}else{{navigator.clipboard.writeText(location.href);this.textContent=\'복사됨 · Copied\'}}">카카오톡·문자 · Share</button>'
            f'<a href="https://twitter.com/intent/tweet?url={u}&text={t}" target="_blank" rel="noopener">X</a>'
            f'<a href="https://www.facebook.com/sharer/sharer.php?u={u}" target="_blank" rel="noopener">Facebook</a>'
            f'<a href="https://www.pinterest.com/pin/create/button/?url={u}&description={t}" target="_blank" rel="noopener">Pinterest</a>'
            f'<a href="https://social-plugins.line.me/lineit/share?url={u}" target="_blank" rel="noopener">LINE</a>'
            '<button type="button" onclick="navigator.clipboard.writeText(location.href);this.textContent=\'복사됨 · Copied\'">링크 복사 · Copy link</button></div>')


def build():
    posts = []
    pdir = os.path.join(BLOG, "posts")
    for f in sorted(os.listdir(pdir)):
        if f.endswith(".md"):
            p = parse(os.path.join(pdir, f))
            if p["dt"] <= TODAY:
                posts.append(p)
    posts.sort(key=lambda p: (p["dt"], p["slug"]), reverse=True)
    c = CFG
    for p in posts:
        url = f"{BASE}/blog/{p['slug']}/"
        tags = "".join(f"<span>#{esc(t)}</span>" for t in p["tags"])
        hero = f'<p><img src="{esc(p["image"])}" alt="{esc(p["title"])}"></p>' if p.get("image") else ""
        body = (f'<p class="meta"><a href="{P}/blog/">{esc(c["blog_title"])}</a> · <time datetime="{p["date"]}">{p["dt"].strftime(c.get("date_fmt","%Y.%m.%d"))}</time></p>'
                f'<h1>{esc(p["title"])}</h1>{hero}{md(p["body"])}'
                f'<p class="tags">{tags}</p>{share(url, p["title"])}<div class="cta">{c["cta_html"]}</div>')
        ld = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"], "description": p["description"],
              "datePublished": p["date"], "dateModified": p["date"], "mainEntityOfPage": url, "image": absu(p.get("image")),
              "author": {"@type": "Organization", "name": c["publisher"]}, "publisher": {"@type": "Organization", "name": c["publisher"]},
              "inLanguage": c.get("lang", "ko"), "keywords": ", ".join(p["tags"])}
        d = os.path.join(BLOG, p["slug"]); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(
            page(fit_title(p["title"], c["site_name"]), p["description"], url, body, p.get("image"), ld, "article"))
    items = "".join(f'<li><a class="t" href="{P}/blog/{p["slug"]}/">{esc(p["title"])}</a><p>{esc(p["description"])}</p>'
                    f'<p class="meta">{p["dt"].strftime(c.get("date_fmt","%Y.%m.%d"))}</p></li>' for p in posts)
    idx = f'<h1>{esc(c["blog_title"])}</h1><p class="meta">{esc(c["blog_intro"])}</p><ul class="list">{items}</ul>'
    open(os.path.join(BLOG, "index.html"), "w", encoding="utf-8").write(
        page(fit_title(c["blog_title"], c["site_name"]), c["blog_intro"], f"{BASE}/blog/", idx))
    # RSS
    rss_items = "".join(f"<item><title>{esc(p['title'])}</title><link>{BASE}/blog/{p['slug']}/</link><guid>{BASE}/blog/{p['slug']}/</guid>"
                        f"<pubDate>{datetime.datetime.combine(p['dt'], datetime.time(9)).strftime('%a, %d %b %Y 00:00:00 +0000')}</pubDate>"
                        f"<description>{esc(p['description'])}</description>{enc(p)}</item>" for p in posts[:30])
    open(os.path.join(BLOG, "feed.xml"), "w", encoding="utf-8").write(
        f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>{esc(c["blog_title"])}</title>'
        f'<link>{BASE}/blog/</link><description>{esc(c["blog_intro"])}</description>{rss_items}</channel></rss>\n')
    # sitemap: drop old blog entries, append current ones
    sm = os.path.join(ROOT, "sitemap.xml")
    if not os.path.exists(sm):
        print(f"built {len(posts)} posts (no sitemap.xml)"); return
    s = open(sm, encoding="utf-8").read()
    s = re.sub(r"\s*<url><loc>" + re.escape(BASE) + r"/blog/[^<]*</loc>.*?</url>", "", s, flags=re.S)
    add = f"\n  <url><loc>{BASE}/blog/</loc><lastmod>{posts[0]['date'] if posts else TODAY}</lastmod></url>" + "".join(
        f"\n  <url><loc>{BASE}/blog/{p['slug']}/</loc><lastmod>{p['date']}</lastmod></url>" for p in posts)
    s = s.replace("</urlset>", add + "\n</urlset>")
    open(sm, "w", encoding="utf-8").write(s)
    print(f"built {len(posts)} posts")


if __name__ == "__main__":
    build()
