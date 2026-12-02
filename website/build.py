#!/usr/bin/env python3
"""Builds the OHS Labs site from experiments/*.md into dist/.

Usage:
  python build.py            # build into dist/
  python build.py --check    # validate the experiments only

Each experiment is one markdown file with YAML front matter. See
experiments/_template.md for every field.
"""

import datetime
import html
import json
import pathlib
import re
import shutil
import sys

import markdown
import yaml

ROOT = pathlib.Path(__file__).resolve().parent
EXPERIMENTS = ROOT / "experiments"
ASSETS = ROOT / "assets"
TEMPLATE = ROOT / "templates" / "index.html"
DIST = ROOT / "dist"
REPO_URL = "https://github.com/ohs-foundation/ohs-labs"
FOUNDATION_URL = "https://ohs.foundation"

# Stage id, label, what it means. The order is the lifecycle order.
STAGES = [
    ("proposal", "Proposal", "An idea we want to run. Looking for owners, data or a deployment to try it in."),
    ("percolating", "Percolating", "Work in progress. A harness exists and early results are coming in."),
    ("published", "Published", "Results, code and write-up are public, so anyone can rerun them."),
    ("graduated", "Graduated", "It worked, and it now lives in an OHS project or pillar."),
]
STAGE_IDS = [s[0] for s in STAGES]
STAGE_LABEL = {s[0]: s[1] for s in STAGES}
# Cards show the most mature work first.
STAGE_RANK = {"graduated": 0, "published": 1, "percolating": 2, "proposal": 3}
CHART_TYPES = {"grouped-bars", "columns", "race"}

MD_EXT = ["extra", "sane_lists"]


def esc(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def md_inline(text):
    out = markdown.markdown(str(text or ""), extensions=MD_EXT)
    return re.sub(r"^<p>(.*)</p>$", r"\1", out.strip(), flags=re.S)


def add_target_blank(h):
    return re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', h)


# ---------------------------------------------------------------- loading


def load(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.S)
    if not m:
        raise ValueError("missing YAML front matter between --- lines")
    meta = yaml.safe_load(m.group(1)) or {}
    meta["body"] = m.group(2)
    meta.setdefault("slug", path.stem)
    return meta


def validate(e, path):
    errs = []
    for f in ("title", "stage", "summary"):
        if not e.get(f):
            errs.append(f"'{f}' is required")
    if e.get("stage") and e["stage"] not in STAGE_IDS:
        errs.append(f"stage '{e['stage']}' must be one of: {', '.join(STAGE_IDS)}")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", str(e.get("slug", ""))):
        errs.append("slug (file name) may use only a-z, 0-9 and -")
    cover = e.get("cover") or {}
    for k in ("from", "to"):
        if cover.get(k) and not HEX.fullmatch(str(cover[k])):
            errs.append(f"cover.{k} must be a colour like #07858A")
    if cover.get("image") and not (ROOT / cover["image"]).exists():
        errs.append(f"cover.image {cover['image']} not found")
    for link in e.get("links") or []:
        if not link.get("label") or not link.get("url"):
            errs.append("every link needs a label and a url")
    charts = {c.get("id"): c for c in e.get("charts") or []}
    for c in charts.values():
        if c.get("type") not in CHART_TYPES:
            errs.append(f"chart {c.get('id')}: type must be one of {', '.join(sorted(CHART_TYPES))}")
        if c.get("type") == "race":
            src = charts.get(c.get("from"))
            if not src:
                errs.append(f"chart {c.get('id')}: from: must name a grouped-bars chart")
            elif c.get("group") not in src.get("groups", []):
                errs.append(f"chart {c.get('id')}: group {c.get('group')} is not in {src['id']}")
    for ref in re.findall(r"\{\{chart:([\w-]+)\}\}", e["body"]):
        if ref not in charts:
            errs.append(f"body uses {{{{chart:{ref}}}}} but no chart has id '{ref}'")
    return [f"{path.name}: {x}" for x in errs]


# ---------------------------------------------------------------- rendering


HEX = re.compile(r"#[0-9a-fA-F]{6}")


def media_style(e):
    """Two brand colours for the soft glow behind a card's headline number."""
    c = e.get("cover") or {}
    a = c.get("from") if HEX.fullmatch(str(c.get("from", ""))) else "#07858A"
    b = c.get("to") if HEX.fullmatch(str(c.get("to", ""))) else "#7262B7"
    return f"--a:{a};--b:{b}"



def byline(e):
    if e.get("byline"):
        return e["byline"]
    parts = []
    if e.get("authors"):
        names = list(e["authors"])
        parts.append(names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1])
    if e.get("date"):
        d = e["date"]
        if isinstance(d, str):
            d = datetime.date.fromisoformat(d)
        parts.append(f"{d:%B} {d.day}, {d.year}")
    return " · ".join(parts)


def kpis_html(e):
    items = e.get("kpis") or []
    if not items:
        return ""
    cells = "".join(f'<div class="kpi"><b>{esc(k["value"])}</b><span>{md_inline(k.get("label", ""))}</span></div>' for k in items[:3])
    return f'<div class="kpis">{cells}</div>'


def video_html(url):
    if not url:
        return ""
    m = re.search(r"(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/embed/)([\w-]{6,})", url)
    if m:
        return f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{m.group(1)}" title="Video" allow="accelerometer; encrypted-media; picture-in-picture" allowfullscreen loading="lazy"></iframe></div>'
    m = re.search(r"vimeo\.com/(\d+)", url)
    if m:
        return f'<div class="video"><iframe src="https://player.vimeo.com/video/{m.group(1)}" title="Video" allow="fullscreen; picture-in-picture" allowfullscreen loading="lazy"></iframe></div>'
    return f'<div class="video"><video controls preload="metadata" src="{esc(url)}"></video></div>'


def body_html(e):
    """Splits the body at '## Eyebrow | Heading' lines into white blocks."""
    chunks = re.split(r"(?m)^## +(.+)$", e["body"])
    out = []

    def render(md_text):
        h = markdown.markdown(md_text, extensions=MD_EXT)
        h = re.sub(r"<p>\s*\{\{kpis\}\}\s*</p>", lambda _: kpis_html(e), h)
        h = re.sub(r"<p>\s*\{\{chart:([\w-]+)\}\}\s*</p>", r'<div class="chart" data-chart="\1"></div>', h)
        return add_target_blank(h)

    pre = chunks[0].strip()
    if pre:
        out.append(render(pre))
    for i in range(1, len(chunks), 2):
        heading, text = chunks[i].strip(), chunks[i + 1]
        eyebrow, _, title = heading.partition("|")
        if not title:
            eyebrow, title = "", eyebrow
        out.append(
            f'<div class="block"><div class="label">{esc(eyebrow.strip())}</div>'
            f'<div class="block-main"><h3>{md_inline(title.strip())}</h3>{render(text)}</div></div>'
        )
    return "\n".join(out)


def card_html(e, idx=None):
    stat = e.get("stat")
    img = (e.get("cover") or {}).get("image")
    if img:
        stat_html = ""
    elif stat:
        stat_html = f'<div class="stat"><b>{esc(stat.get("value"))}</b><span>{esc(stat.get("label", ""))}</span></div>'
    else:
        quiet = "Up for grabs" if e["stage"] == "proposal" else STAGE_LABEL[e["stage"]]
        stat_html = f'<div class="stat quiet"><b>{quiet}</b></div>'
    img_html = f'<img class="cover" src="{esc(img)}" alt="" loading="lazy"/>' if img else ""
    stat_line = f'\n          <div class="card-stat"><b>{esc(stat.get("value"))}</b> {esc(stat.get("label", ""))}</div>' if stat else ""
    exp_tag = f'<span class="exp-id">EXP-{idx:02d}</span>' if idx is not None else ""
    return f"""      <a class="card{' featured' if e.get('featured') else ''}" href="#/{e['slug']}" data-id="{e['slug']}" data-s="{e['stage']}">
        <div class="card-media{' has-img' if img else ''}" style="{media_style(e)}">{img_html}{stat_html}</div>
        <div class="card-body">
          <div class="card-meta"><span class="stage st-{e['stage']}">{STAGE_LABEL[e['stage']]}</span>{exp_tag}</div>
          <h3>{esc(e['title'])}</h3>
          <p>{esc(e['summary'])}</p>{stat_line}
          <div class="card-foot"><span class="label">{esc(byline(e))}</span><span class="arrow" aria-hidden="true">→</span></div>
        </div>
      </a>"""


def chart_data(c):
    c = dict(c)
    if c.get("note"):
        c["note"] = add_target_blank(md_inline(c["note"]))
    return c


# ---------------------------------------------------------------- main


def main(argv):
    files = sorted(p for p in EXPERIMENTS.glob("*.md") if not p.name.startswith("_"))
    exps, errors = [], []
    for p in files:
        try:
            e = load(p)
        except Exception as ex:  # report every broken file, not just the first
            errors.append(f"{p.name}: {ex}")
            continue
        errors += validate(e, p)
        exps.append(e)
    slugs = [e["slug"] for e in exps]
    for s in {s for s in slugs if slugs.count(s) > 1}:
        errors.append(f"slug '{s}' is used twice")
    if errors:
        print("Build failed:\n  " + "\n  ".join(errors), file=sys.stderr)
        return 1
    print(f"{len(exps)} experiments OK")
    if "--check" in argv:
        return 0

    exps.sort(key=lambda e: (not e.get("featured"), STAGE_RANK[e["stage"]], e.get("order", 100), e["title"]))
    counts = {s: sum(e["stage"] == s for e in exps) for s in STAGE_IDS}

    filters = ['        <button class="chip active" data-f="all">All<span class="count">%d</span></button>' % len(exps)]
    filters += [f'        <button class="chip" data-f="{s}">{STAGE_LABEL[s]}<span class="count">{counts[s]}</span></button>' for s in STAGE_IDS]
    steps = [
        f'      <a class="step" href="#experiments" data-jump="{sid}"><div class="step-top"><span class="n">0{i + 1}</span><span class="stage st-{sid}">{label}</span></div><p>{esc(desc)}</p><div class="count">{counts[sid]} now →</div></a>'
        for i, (sid, label, desc) in enumerate(STAGES)
    ]
    cards, bodies, data = [], [], {"stages": [{"id": s, "label": l, "desc": d} for s, l, d in STAGES], "experiments": []}
    for i, e in enumerate(exps):
        cards.append(card_html(e, i + 1))
        bodies.append(f'<template id="body-{e["slug"]}">{video_html(e.get("video"))}{body_html(e)}</template>')
        inv = e.get("involve") or {}
        data["experiments"].append({
            "slug": e["slug"], "title": e["title"], "stage": e["stage"], "summary": e["summary"],
            "byline": byline(e), "style": media_style(e), "links": e.get("links") or [],
            "charts": [chart_data(c) for c in e.get("charts") or []],
            "involve": {"title": inv.get("title", ""), "text": inv.get("text", "")},
        })

    page = TEMPLATE.read_text(encoding="utf-8")
    version = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d%H%M%S")
    for key, val in {
        "FILTERS": "\n".join(filters), "CARDS": "\n".join(cards), "STEPS": "\n".join(steps),
        "BODIES": "\n".join(bodies), "COUNT": str(len(exps)), "REPO_URL": REPO_URL,
        "FOUNDATION_URL": FOUNDATION_URL, "VERSION": version,
        "DATA": json.dumps(data, ensure_ascii=False, default=str).replace("</", "<\\/"),
    }.items():
        page = page.replace("{{" + key + "}}", val)

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    shutil.copytree(ASSETS, DIST / "assets")
    (DIST / "index.html").write_text(page, encoding="utf-8")

    # A small share page per experiment, so links unfurl with the right title.
    for e in exps:
        d = DIST / "e" / e["slug"]
        d.mkdir(parents=True)
        img = (e.get("cover") or {}).get("image")
        is_raster = bool(img and img.lower().endswith((".png", ".jpg", ".jpeg", ".webp")))
        og_img = f'\n<meta property="og:image" content="../../{esc(img)}"/>' if is_raster else ""
        (d / "index.html").write_text(
            f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"/>
<title>{esc(e['title'])} — OHS Labs</title>
<meta property="og:title" content="{esc(e['title'])} — OHS Labs"/>
<meta property="og:description" content="{esc(e['summary'])}"/>{og_img}
<meta name="description" content="{esc(e['summary'])}"/>
<meta http-equiv="refresh" content="0; url=../../#/{e['slug']}"/>
<link rel="canonical" href="../../#/{e['slug']}"/></head>
<body><a href="../../#/{e['slug']}">{esc(e['title'])}</a></body></html>
""", encoding="utf-8")
    print(f"Wrote {DIST / 'index.html'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
