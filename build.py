"""Build leonardocastaneda.com from content.json.

    python3 build.py            -> writes the finished site into ./docs

Edit content.json (or ask Claude to), then run this again. Every page keeps
its original file name, so old links like about.html keep working.
"""
import json, html, shutil
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).parent
SITE = json.loads((ROOT / "content.json").read_text(encoding="utf-8"))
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

def heading(b, tag="h2", extra_style=""):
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
    img = f'<img src="{url(b["src"])}"{srcset(b["src"])} alt="{esc(b.get("alt"))}" loading="lazy" decoding="async"{pos}>'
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

def page_html(p):
    nav = "".join(nav_link(n, p["file"]) for n in SITE["nav"])
    logo = SITE["logo"]
    social = "".join(f'<a href="{esc(s["href"])}" target="_blank" rel="noopener" aria-label="{esc(s["label"])}">'
                     f'<img src="{url(s["img"])}" alt=""></a>' for s in SITE["social"])
    blocks = "".join(render(b, COL) for b in p["blocks"])
    title = p["title"] if p["file"] == "index.html" else f'{p["title"]} | Leo Castañeda'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="claude:search" content="Portfolio website of an artist and video game designer, rebuilt from its original Adobe Muse version. Black top menu in a squared display font, full-screen textured backgrounds, and pages for each exhibition with large installation photos, videos, and text panels. Includes about, CV, press, and works pages.">
<meta name="description" content="Leo Castañeda: multimedia artist and video game designer exploring Latin American Surrealism in the Digital Age.">
<link rel="preload" href="fonts/knarfart.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css">
<style>html{{{bg_css(p["background"])}}}</style>
</head>
<body class="page-{p['file'][:-5]}">
<header class="top">
  <a class="logo" href="{esc(logo['href'])}">{esc(logo['label'])}</a>
  <nav>{nav}</nav>
</header>
<main class="col">
{blocks}
</main>
<div class="social">{social}</div>
{three_tag(p)}</body>
</html>
"""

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
    for old in DIST.glob("*.html"): old.unlink()          # images/ and CNAME are left alone
    shutil.copy(ROOT / "style.css", DIST / "style.css")
    (DIST / "fonts").mkdir(exist_ok=True)
    for f in ("knarfart.woff2", "knarfart.ttf"):
        shutil.copy(ROOT / f, DIST / "fonts" / f)
    (DIST / "CNAME").write_text("leonardocastaneda.com\n")
    (DIST / ".nojekyll").write_text("")
    from urllib.parse import unquote
    used, missing = set(), []
    for p in SITE["pages"]:
        out = page_html(p)
        (DIST / p["file"]).write_text(out, encoding="utf-8")
        for chunk in out.split('images/')[1:]:
            used.add(unquote(chunk.split('"')[0].split("'")[0].split(" ")[0]))
    missing = [u for u in sorted(used) if not (IMAGES / u).exists()]
    print(f"built {len(SITE['pages'])} pages, {len(used) - len(missing)} images -> {DIST}")
    if missing: print("missing images:", missing)

if __name__ == "__main__":
    main()
