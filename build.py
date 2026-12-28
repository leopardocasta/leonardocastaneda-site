"""Build leonardocastaneda.com from content.json.

    python3 build.py            -> writes the finished site into ./docs

Edit content.json (or ask Claude to), then run this again. Every page keeps
its original file name, so old links like about.html keep working.
"""
import json, html, re, shutil
from datetime import date
from fnmatch import fnmatch
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).parent
SITE = json.loads((ROOT / "content.json").read_text(encoding="utf-8"))
SEO = json.loads((ROOT / "seo.json").read_text(encoding="utf-8"))  # titles, descriptions, image text
DIST = ROOT / "docs"          # GitHub Pages serves this folder
IMAGES = DIST / "images"      # every image lives here, once
COL = 930  # width of the original centered column, in px

def esc(s): return html.escape(s or "", quote=True)
def url(name): return name if name.startswith("http") else "images/" + quote(name)

def srcset(name):
    if name.startswith("http"): return ""
    stem, dot, ext = name.rpartition(".")
    retina = f"{stem}-r.{ext}"
    if (IMAGES / retina).exists():
        return f' srcset="{url(name)} 1x, {url(retina)} 2x"'
    return ""

def pct(v, of): return f"{v / of * 100:.3f}%"

def box_style(b, parent_w):
    st = [f"--g:{b.get('gap', 0)}"]
    if b.get("overlap"): st.append(f"--ov:{b['overlap']}")
    if not b.get("full") and "w" in b:
        st.append(f"--x:{pct(b['x'], parent_w)}")
        st.append(f"--w:{pct(b['w'], parent_w)}")
    if "ratio" in b:
        st.append(f"aspect-ratio:{b['ratio']}")
    if b["type"] == "heading" and "w" in b:
        st.append(f"--tw:{b['w']}px")
    return ";".join(st)

def video_embed(src):
    return (f'<iframe src="{esc(src)}" title="Video" loading="lazy" allowfullscreen '
            f'allow="autoplay; fullscreen; picture-in-picture; encrypted-media"></iframe>')

PAGE = {}   # what the page being built has used so far: main heading, first image

def alt_for(b, following=None):
    """Text for an image: its own, else its caption on the paintings and VR pages, else seo.json."""
    if b.get("alt"): return b["alt"]
    if b.get("caption"): return b["caption"]
    name = b.get("src", "")
    if name in SEO["alt"]: return SEO["alt"][name]
    return next((t for k, t in SEO["alt"].items() if fnmatch(name, k)), "")

def caption_alts(blocks):
    """On the paintings page every image is followed by its caption: use that as its text."""
    for b, n in zip(blocks, blocks[1:]):
        if b["type"] == "image" and n["type"] == "text" and not b.get("alt"):
            t = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", n["html"]))).strip()
            if 0 < len(t) < 130: b["caption"] = f"{t}. Painting by Leo Castañeda"
        caption_alts(b.get("children", []))

def heading(b, tag=None, extra_style=""):
    if not tag:   # the first heading on a page is its main one
        tag = "h2" if PAGE.get("h1") else "h1"; PAGE["h1"] = True
    st = f"--fs:{b.get('size', 30)}px;font-size:{b.get('size', 30)}px;color:{b.get('color', '#000')};text-align:{b.get('align', 'left')}"
    txt = esc(b["text"])
    if b.get("link"): txt = f'<a href="{esc(b["link"])}">{txt}</a>'
    sub = f'<p class="sub">{b["sub"]}</p>' if b.get("sub") else ""
    return f'<{tag} class="hd" style="{st}{extra_style}">{txt}</{tag}>{sub}'

def overlay(o):
    st = f"left:{o['left']}%;top:{o['top']}%;width:{o['width']}%"
    if o["type"] == "heading":
        hs = f'font-size:{o.get("size", 15)}px;color:{o.get("color", "#fff")};text-align:{o.get("align", "center")}'
        inner = f'<span class="hd" style="{hs}">{esc(o["text"])}</span>'
    elif o["type"] == "image":
        inner = f'<img src="{url(o["src"])}"{srcset(o["src"])} alt="{esc(o.get("alt"))}">'
    else:
        inner = f'<div class="text">{o.get("html", "")}</div>'
    if o.get("link"):
        return f'<a class="ov {o["type"]}{" sm" if o.get("small") else ""}" style="{st}" href="{esc(o["link"])}">{inner}</a>'
    return f'<div class="ov {o["type"]}" style="{st}">{inner}</div>'

def render(b, parent_w):
    t = b["type"]
    cls = ["b", t] + (["full"] if b.get("full") else [])
    style = box_style(b, parent_w)
    if t == "panel":
        kids = "".join(render(c, b["w"]) for c in b.get("children", []))
        return (f'<section class="{" ".join(cls)}" style="{style};background:{b["color"]};'
                f'padding-bottom:{b.get("padBottom", 0)}px">{kids}</section>')
    if t == "text":
        ts = f"color:{b['color']};font-size:{b['size']}px;text-align:{b['align']}"
        if b.get("lineHeight"): ts += f";line-height:{b['lineHeight']}px"
        if b.get("linkColor"): ts += f";--link:{b['linkColor']}"
        return f'<div class="{" ".join(cls)}" style="{style};{ts}">{b["html"]}</div>'
    if t == "heading":
        mh = f";min-height:{b['minHeight']}px" if b.get("minHeight") else ""
        return f'<div class="{" ".join(cls)}" style="{style}{mh}">{heading(b)}</div>'
    if t == "grid":
        cells = "".join(
            f'<a class="cell" href="{esc(i["link"])}"><img src="{url("thumbs/" + Path(i["src"]).stem + ".jpg")}" '
            f'alt="{esc(i["title"])}" loading="lazy" decoding="async">'
            f'<span>{esc(i["title"])}</span></a>' for i in b["items"])
        return f'<div class="{" ".join(cls)}" style="{style}">{cells}</div>'
    if t == "video":
        return f'<div class="{" ".join(cls)}" style="{style}">{video_embed(b["src"])}</div>'
    # image / title / label
    pos = ""
    if b.get("frame"):
        fx, fw, fh = b["frame"]; crop = b.get("cropTop", 0); vis = fh - crop
        pos = (f' style="position:absolute;left:{fx / 1440 * 100:.3f}%;width:{fw / 1440 * 100:.3f}%;'
               f'top:{-crop / vis * 100:.3f}%;height:{fh / vis * 100:.3f}%;max-width:none"')
    first = b.get("full") and not PAGE.get("img"); PAGE["img"] = True
    load = 'fetchpriority="high"' if first else 'loading="lazy"'
    img = f'<img src="{url(b["src"])}"{srcset(b["src"])} alt="{esc(alt_for(b))}" {load} decoding="async"{pos}>'
    ovs = "".join(overlay(o) for o in b.get("overlays", []))
    if b.get("link"):
        img = f'<a href="{esc(b["link"])}" class="fill">{img}</a>'
    if ovs: cls.append("has-ov")
    return f'<figure class="{" ".join(cls)}" style="{style}">{img}{ovs}</figure>'

def bg_css(bg):
    parts = [f"background-color:{bg.get('color', '#000')}"]
    if bg.get("image"):
        parts.append(f"background-image:url('{url(bg['image'])}')")
        parts.append(f"background-repeat:{bg.get('repeat', 'repeat')}")
        parts.append(f"background-position:{bg.get('position', 'center top')}")
        parts.append(f"background-attachment:{bg.get('attachment', 'scroll')}")
        if bg.get("size"): parts.append(f"background-size:{bg['size']}")
    return ";".join(parts)

def nav_link(n, current):
    cur = ' aria-current="page"' if n["href"] == current else ""
    return f'<a href="{esc(n["href"])}"{cur}>{esc(n["label"])}</a>'

def three_tag(p):
    t = p.get("three")
    if not t: return ""
    model = f' data-model="{esc(t["model"])}"' if t.get("model") else ""
    return f'<script type="module" src="js/floaters.js"{model} data-count="{t.get("count", 6)}"></script>\n'

def address(file): return SEO["site"] + ("" if file == "index.html" else file)

def share_image(p, meta):
    def walk(bs):
        for b in bs:
            if b["type"] == "image" and not b["src"].startswith("http") and b["src"].endswith(".jpg"): yield b["src"]
            yield from walk(b.get("children", []))
    return meta.get("image") or next(walk(p["blocks"]), SEO["pages"]["index.html"]["image"])

def schema(p, meta, title, img):
    """Facts for search engines, all taken from the About page and CV."""
    home, me = SEO["site"], SEO["site"] + "#leo"
    person = {"@type": "Person", "@id": me, "name": "Leo Castañeda",
      "alternateName": ["Leonardo Castañeda", "Leo Castaneda", "Leonardo Castaneda"], "url": home,
      "image": home + url("leocastanedaheadshotvanessadiaz.jpg"),
      "jobTitle": ["Multimedia artist", "Video game designer"], "description": SEO["pages"]["about.html"]["desc"],
      "birthPlace": {"@type": "Place", "name": "Cali, Colombia"}, "homeLocation": {"@type": "Place", "name": "Miami, Florida"},
      "alumniOf": [{"@type": "CollegeOrUniversity", "name": "The Cooper Union"}, {"@type": "CollegeOrUniversity", "name": "Hunter College"}],
      "sameAs": ["https://www.instagram.com/leocastaneda__/", "https://whitney.org/artists/21811", "https://www.unitedstatesartists.org/artists/leo-castaneda", "https://camoflux.com"]}
    page = {"@type": {"about.html": "ProfilePage", "works.html": "CollectionPage", "archive.html": "CollectionPage"}.get(p["file"], "WebPage"),
      "@id": address(p["file"]), "url": address(p["file"]), "name": title, "description": meta["desc"], "inLanguage": "en",
      "isPartOf": {"@id": home + "#site"}, "primaryImageOfPage": {"@type": "ImageObject", "url": home + url(img)}}
    page["mainEntity" if p["file"] == "about.html" else "about"] = {"@id": me}
    graph = [{"@type": "WebSite", "@id": home + "#site", "url": home, "name": "Leo Castañeda", "alternateName": "leonardocastaneda.com"}, person, page]
    if p["file"] == "video-games.html":
        graph += [{"@type": "VideoGame", "name": "Camoflux: Levels & Bosses", "author": {"@id": me}, "genre": "Exploration",
                   "url": "https://store.steampowered.com/app/897980/Camoflux_Levels__Bosses/", "image": home + url("touch terraforming.jpg")},
                  {"@type": "VideoGame", "name": "Camoflux: Recall Grotto", "author": {"@id": me}, "gamePlatform": "Web browser", "datePublished": "2026",
                   "url": home + "whitney-artport.html", "image": home + url("2026 camoflux recall grotto hd screenshot.jpg")}]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("<", "\\u003c")

def page_html(p):
    PAGE.clear()
    meta = SEO["pages"][p["file"]]
    home = p["file"] == "index.html"
    hidden = "" if home or not meta.get("h1") else f'<h1 class="vh">{esc(meta["h1"])}</h1>\n'
    if home or hidden: PAGE["h1"] = True
    if p["file"] == "paintings.html": caption_alts(p["blocks"])
    nav = "".join(nav_link(n, p["file"]) for n in SITE["nav"])
    logo = SITE["logo"]
    social = "".join(f'<a href="{esc(s["href"])}" target="_blank" rel="noopener" aria-label="{esc(s["label"])}">'
                     f'<img src="{url(s["img"])}" alt=""></a>' for s in SITE["social"])
    blocks = "".join(render(b, COL) for b in p["blocks"])
    title, desc, here = meta["title"], meta["desc"], address(p["file"])
    img = share_image(p, meta); pic = SEO["site"] + url(img)
    robots = '<meta name="robots" content="noindex">' if meta.get("noindex") else '<meta name="robots" content="max-image-preview:large">'
    name = f'<a class="logo" href="{esc(logo["href"])}">{esc(logo["label"])}</a>'
    if home: name = f'<h1 class="site">{name}</h1>'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(here)}">
{robots}
<meta property="og:type" content="{'profile' if p['file'] == 'about.html' else 'website'}">
<meta property="og:site_name" content="Leo Castañeda">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(here)}">
<meta property="og:image" content="{esc(pic)}">
<meta property="og:image:alt" content="{esc(alt_for({'src': img}) or title)}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{schema(p, meta, title, img)}</script>
<link rel="preload" href="fonts/knarfart.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css">
<style>html{{{bg_css(p["background"])}}}</style>
</head>
<body class="page-{p['file'][:-5]}">
<header class="top">
  {name}
  <nav>{nav}</nav>
</header>
<main class="col">
{hidden}{blocks}
</main>
<div class="social">{social}</div>
{three_tag(p)}</body>
</html>
"""

def search_files(before, old_pages):
    """sitemap.xml, robots.txt and the page shown for a wrong address."""
    rows = []
    for p in SITE["pages"]:
        if SEO["pages"][p["file"]].get("noindex"): continue
        new, here = (DIST / p["file"]).read_text(encoding="utf-8"), address(p["file"])
        kept = re.search(re.escape(f"<loc>{here}</loc>") + r"<lastmod>([^<]+)", before)   # date moves only when the page changes
        day = kept.group(1) if kept and old_pages.get(p["file"]) == new else date.today().isoformat()
        pics = dict.fromkeys(re.findall(r'<img src="(images/(?!thumbs/)[^"]+\.jpg)"', new.split("<main")[1]))
        rows.append(f"<url><loc>{here}</loc><lastmod>{day}</lastmod>" + "".join(
            f"<image:image><image:loc>{SEO['site']}{esc(u)}</image:loc></image:image>" for u in pics) + "</url>")
    (DIST / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + "\n".join(rows) + "\n</urlset>\n", encoding="utf-8")
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SEO['site']}sitemap.xml\n")
    nav = "".join(f'<a href="/{esc(n["href"])}">{esc(n["label"])}</a>' for n in SITE["nav"])
    (DIST / "404.html").write_text(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page not found | Leo Castañeda</title><meta name="robots" content="noindex"><link rel="stylesheet" href="/style.css"></head>
<body><header class="top"><a class="logo" href="/">{esc(SITE["logo"]["label"])}</a><nav>{nav}</nav></header>
<main style="padding:140px 24px;text-align:center;color:#fff"><h1 class="hd" style="font-size:30px">page not found</h1>
<p><a href="/works.html" style="color:#54ff5b">See all works</a></p></main></body></html>
""", encoding="utf-8")

def cv_html(text, pdf=None):
    """cv.txt -> paragraphs. Blank line = spacer. [label](url) = link."""
    import re
    out = []
    if pdf: out += [f'<p><a href="{esc(pdf)}" target="_blank" rel="noopener">PDF Link</a></p>', '<p class="sp"></p>']
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            out.append('<p class="sp"></p>'); continue
        h = esc(line)
        h = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)",
                   lambda m: (f'<a href="{m.group(2)}" target="_blank" rel="noopener">{m.group(1)}</a>'
                              if m.group(2).startswith("http") else f'<a href="{m.group(2)}">{m.group(1)}</a>'), h)
        out.append(f"<p>{h}</p>")
    return "\n".join(out)

def main():
    cvfile = ROOT / "cv.txt"
    if cvfile.exists():
        for p in SITE["pages"]:
            if p["file"] == "cv.html":
                blk = next(b for b in p["blocks"] if b["type"] == "text")
                blk["html"] = cv_html(cvfile.read_text(encoding="utf-8"), p.get("cvPdf"))
    DIST.mkdir(exist_ok=True)
    old_pages = {f.name: f.read_text(encoding="utf-8") for f in DIST.glob("*.html")}
    for old in DIST.glob("*.html"): old.unlink()          # images/ and CNAME are left alone
    shutil.copy(ROOT / "style.css", DIST / "style.css")
    (DIST / "fonts").mkdir(exist_ok=True)
    for f in ("knarfart.woff2", "knarfart.ttf"):
        shutil.copy(ROOT / f, DIST / "fonts" / f)
    (DIST / "CNAME").write_text("leonardocastaneda.com\n")
    (DIST / ".nojekyll").write_text("")
    from urllib.parse import unquote
    before = (DIST / "sitemap.xml").read_text() if (DIST / "sitemap.xml").exists() else ""
    used, missing = set(), []
    for p in SITE["pages"]:
        out = page_html(p)
        (DIST / p["file"]).write_text(out, encoding="utf-8")
        for chunk in out.split('images/')[1:]:
            used.add(unquote(chunk.split('"')[0].split("'")[0].split(" ")[0]))
    search_files(before, old_pages)
    missing = [u for u in sorted(used) if not (IMAGES / u).exists()]
    print(f"built {len(SITE['pages'])} pages, {len(used) - len(missing)} images -> {DIST}")
    if missing: print("missing images:", missing)

if __name__ == "__main__":
    main()
