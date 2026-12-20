#!/usr/bin/env python3
"""Static build for the Nagaiware site. No dependencies.

  python3 scripts/build.py            public build -> dist/   (released apps only)
  python3 scripts/build.py --drafts   preview build -> dist-preview/ (also renders drafts/ under /_drafts/<slug>/, noindex)

Released apps live in apps/<slug>/app.json. Unreleased apps live in drafts/<slug>/app.json and are NEVER
written to the public build. The public build fails if any draft slug or name leaks into dist/.
"""
import html, json, shutil, sys, datetime, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
PREVIEW = "--drafts" in sys.argv
OUT = ROOT / ("dist-preview" if PREVIEW else "dist")
SITE = "https://altondevir.github.io"
e = html.escape

def read(p): return (ROOT / p).read_text(encoding="utf-8")
def load(d):
    out = []
    base = ROOT / d
    if base.is_dir():
        for f in sorted(base.glob("*/app.json")):
            out.append(json.loads(f.read_text(encoding="utf-8")))
    return out

released = [a for a in load("apps") if not a.get("draft")]
drafts = load("drafts")

# Privacy policy pages, served at /privacy/<slug>/. The app links to this exact URL, so it is
# rendered in the public build too. The board explicitly directed publishing the Kumigen policy
# (INF-173) even though the Kumigen app page is still a draft, so these paths are exempt from the
# draft leak check below.
PRIVACY = [("kumigen", "src/pages/privacy-kumigen.html")]

def app_href(a, draft=False):
    return f"/_drafts/{a['slug']}/" if draft else f"/apps/{a['slug']}/"

def chrome(current=None):
    items = []
    if released:
        items.append(("Apps", "/#apps", current == "apps"))
    items.append(("Studio", "/#studio", False))
    nav = "\n".join(f'        <li><a href="{h}"{" aria-current=\"page\"" if c else ""}>{t}</a></li>' for t, h, c in items)
    menu = "\n".join(f'    <li><a href="{h}">{t}</a></li>' for t, h, _ in items)
    header = read("src/partials/header.html").replace("{{nav_items}}", nav).replace("{{menu_items}}", menu)
    apps_col = ""
    if released:
        links = "".join(f'<li><a href="{app_href(a)}">{e(a["name"])}</a></li>' for a in released)
        apps_col = f"      <div><h2>Apps</h2><ul>{links}</ul></div>"
    footer = read("src/partials/footer.html").replace("{{footer_apps}}", apps_col).replace("{{year}}", str(datetime.date.today().year))
    return header, footer

def card(a):
    chips = "".join(f'<li class="label-s chip">{e(p)}</li>' for p in a.get("platforms", []))
    return (f'<a class="app-card" href="{app_href(a)}" style="--card-accent:{e(a["theme"]["accent"])}">'
            f'<div class="app-card-top"><span class="app-card-icon" aria-hidden="true" style="background:{e(a["theme"]["accent"])};color:{e(a["theme"]["accent-ink"])}">{e(a.get("icon_glyph",""))}</span>'
            f'<div><h3>{e(a["name"])}</h3><p class="muted">{e(a["descriptor"])}</p></div></div>'
            f'<p class="app-card-desc">{e(a["description"])}</p>'
            f'<div class="app-card-foot"><ul class="chips">{chips}</ul><span class="arrow" aria-hidden="true">↗</span></div></a>')

def apps_section():
    if not released:
        return "", "01", '          <a class="btn btn-secondary" href="#studio">About the studio</a>'
    n = len(released)
    note = '<p class="apps-note faint">We release rarely. When we do, it is ready.</p>' if n == 1 else ""
    cards = "".join(card(a) for a in released)
    sec = (f'  <section class="section" id="apps" aria-labelledby="apps-h"><div class="container">'
           f'<div class="section-head"><h2 class="label" id="apps-h"><span class="idx" aria-hidden="true">01 / </span>Apps</h2>'
           f'<span class="label-s faint">{n} app{"s" if n != 1 else ""}</span></div>'
           f'<div class="apps-grid">{cards}{note}</div></div></section>')
    ctas = ('          <a class="btn btn-primary" href="#apps">See the apps</a>\n'
            '          <a class="btn btn-secondary" href="#studio">About the studio</a>')
    return sec, "02", ctas

def render_app(a, draft):
    t = a["theme"]
    style = ";".join(f"--app-{k}:{v}" for k, v in t.items())
    def label(key, hid):
        en, ja = a["labels"][key] if "labels" in a else (key.title(), None)
        jaspan = f'<span class="div" aria-hidden="true"></span><span class="ja" lang="ja">{e(ja)}</span>' if ja else ""
        return f'<h2 id="{hid}">{e(en)}</h2>{jaspan}'
    pending = '<span class="pending">Screenshot pending</span>'
    def shot_img(s):
        return f'<img src="{e(s["src"])}" alt="{e(s["alt"])}" width="1290" height="2796" loading="lazy" decoding="async">' if s.get("src") else pending
    gal = a.get("gallery", [])
    gallery = "\n".join(
        f'        <figure class="shot" style="margin:0"><div class="frame"><div class="screen" role="img" aria-label="{e(s["alt"])}">{shot_img(s)}</div></div><figcaption>{e(s.get("caption",""))}</figcaption></figure>'
        if not s.get("src") else
        f'        <figure class="shot" style="margin:0"><div class="frame"><div class="screen">{shot_img(s)}</div></div><figcaption>{e(s.get("caption",""))}</figcaption></figure>'
        for s in gal)
    feats = "\n".join(
        f'    <article class="feature"><div class="ftext"><span class="idx">{i+1:02d}</span><h3>{e(f["title"])}</h3><p>{e(f["body"])}</p></div>'
        f'<div class="fmedia" role="img" aria-label="Placeholder image">{pending}</div></article>' for i, f in enumerate(a.get("features", [])))
    details = "\n".join(f'      <div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in a.get("details", {}).items())
    cards = []
    for title, line, url in (("Support", "Get help", a.get("support_url")), ("Privacy", "Read the policy", a.get("privacy_url"))):
        if url:
            cards.append(f'      <a class="card-link" href="{e(url)}"><div><strong>{title}</strong><span>{line}</span></div><span aria-hidden="true">↗</span></a>')
        else:
            cards.append(f'      <div class="card-link"><div><strong>{title}</strong><span>Link pending release</span></div></div>')
    store = ""
    s = a.get("store", {})
    if s:
        store = '<div class="store-row">' + "".join(f'<a href="{e(u)}">{e(n)}</a>' for n, u in s.items()) + "</div>"
    header, footer = chrome("apps")
    page = (read("templates/app.html")
        .replace("{{header}}", header).replace("{{footer}}", footer)
        .replace("{{name}}", e(a["name"])).replace("{{tagline}}", e(a["tagline"]))
        .replace("{{meta_description}}", e(a["meta_description"])).replace("{{paper}}", e(t["paper"]))
        .replace("{{theme_style}}", e(style)).replace("{{icon_glyph}}", e(a.get("icon_glyph", "")))
        .replace("{{platform_line}}", " · ".join(e(p) for p in a.get("platform_line", [])))
        .replace("{{store_row}}", store)
        .replace("{{hero_shot}}", shot_img(gal[0]) if gal and gal[0].get("src") else pending)
        .replace("{{label_screens}}", label("screens", "screens-h")).replace("{{label_features}}", label("features", "features-h"))
        .replace("{{label_details}}", label("details", "details-h"))
        .replace("{{gallery}}", gallery).replace("{{features}}", feats).replace("{{details}}", details)
        .replace("{{support_cards}}", "\n".join(cards)))
    if draft:
        page = (page.replace("{{robots}}", '<meta name="robots" content="noindex, nofollow">').replace("{{canonical}}", "")
                .replace("{{draft_banner}}", '<div class="draft-banner label-s">Draft. Not published. Internal preview only.</div>')
                .replace("{{draft_chip}}", '<span class="draft-chip label-s">Draft</span>'))
    else:
        page = (page.replace("{{robots}}", "").replace("{{canonical}}", f'<link rel="canonical" href="{SITE}{app_href(a)}">')
                .replace("{{draft_banner}}", "").replace("{{draft_chip}}", ""))
    return page

def main():
    if OUT.exists(): shutil.rmtree(OUT)
    shutil.copytree(ROOT / "site", OUT)
    header, footer = chrome()
    sec, studio_idx, ctas = apps_section()
    (OUT / "index.html").write_text(read("src/pages/index.html")
        .replace("{{header}}", header).replace("{{footer}}", footer).replace("{{apps_section}}", sec)
        .replace("{{studio_index}}", studio_idx).replace("{{hero_ctas}}", ctas), encoding="utf-8")
    (OUT / "404.html").write_text(read("src/pages/404.html").replace("{{header}}", header).replace("{{footer}}", footer), encoding="utf-8")
    urls = [SITE + "/"]
    for a in released:
        d = OUT / "apps" / a["slug"]; d.mkdir(parents=True)
        (d / "index.html").write_text(render_app(a, False), encoding="utf-8")
        urls.append(SITE + app_href(a))
    # privacy policy pages: fixed public URLs because the apps link to them
    privacy_paths = set()
    for slug, src in PRIVACY:
        d = OUT / "privacy" / slug; d.mkdir(parents=True)
        privacy_paths.add(d / "index.html")
        page = read(src).replace("{{header}}", header).replace("{{footer}}", footer)
        if PREVIEW:
            page = page.replace("{{robots}}", '<meta name="robots" content="noindex, nofollow">').replace("{{canonical}}", "")
        else:
            page = page.replace("{{robots}}", "").replace("{{canonical}}", f'<link rel="canonical" href="{SITE}/privacy/{slug}/">')
        (d / "index.html").write_text(page, encoding="utf-8")
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n" if not PREVIEW else "User-agent: *\nDisallow: /\n", encoding="utf-8")
    if PREVIEW:
        for a in drafts:
            d = OUT / "_drafts" / a["slug"]; d.mkdir(parents=True)
            (d / "index.html").write_text(render_app(a, True), encoding="utf-8")
    else:
        # leak check: no draft identifier may appear anywhere in the public build
        needles = set()
        for a in drafts:
            needles |= {a["slug"].lower(), a["name"].lower(), a.get("short_name", a["name"]).lower()}
        needles |= {"bilingual reader", "bilingual-reader", "_drafts", "paired reader"}
        for f in OUT.rglob("*"):
            if f.is_file() and f not in privacy_paths:
                txt = f.read_bytes().decode("utf-8", "ignore").lower()
                for n in needles:
                    if n in txt:
                        sys.exit(f"LEAK: '{n}' found in {f.relative_to(OUT)}")
    print(f"built {OUT.relative_to(ROOT)} ({len(released)} released app(s), {'drafts rendered' if PREVIEW else 'no drafts'})")

main()
