#!/usr/bin/env python3
"""Build the Kalkkompass static site into public-site/."""

from __future__ import annotations

import html
import json
import re
import shutil
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
TEMPLATES = ROOT / "templates"
STATIC = ROOT / "static"
OUT = ROOT / "public-site"

SITE = {
    "name": "Kalkkompass",
    "tagline": "Orientierung bei hartem Wasser",
    "description": (
        "Wasserhärte verstehen und Haushaltsgeräte pflegen: "
        "Kaffeevollautomat, Spülmaschine und Kalk im Alltag. "
        "Mit Rechner nach dem Wasch- und Reinigungsmittelgesetz."
    ),
    "language": "de",
    "base_url": "https://kalkkompass.github.io",
    "build_date": date(2026, 12, 7),
    "show_impressum": True,
    "goatcounter": "",
    "google_site_verification": "",
}

LEGAL_PENDING = "Angaben folgen in Kürze."
LEGAL: dict[str, str] = {}


def load_site_config() -> None:
    """Fill SITE and LEGAL from site.json (easy to update without touching code)."""
    path = ROOT / "site.json"
    if not path.exists():
        return
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("base_url"):
        SITE["base_url"] = str(data["base_url"]).rstrip("/")
    if "show_impressum" in data:
        SITE["show_impressum"] = bool(data["show_impressum"])
    code = str(data.get("goatcounter") or "").strip().lower()
    SITE["goatcounter"] = code if re.fullmatch(r"[a-z0-9-]+", code) else ""
    token = str(data.get("google_site_verification") or "").strip()
    SITE["google_site_verification"] = (
        token if re.fullmatch(r"[A-Za-z0-9_-]+", token) else ""
    )
    legal = data.get("legal") or {}
    if isinstance(legal, dict):
        LEGAL.update({str(k): "" if v is None else str(v) for k, v in legal.items()})


def abs_url(path: str = "/") -> str:
    base = SITE["base_url"].rstrip("/")
    if not path or path == "/":
        return base + "/"
    if path.startswith("http://") or path.startswith("https://"):
        return path
    return base + (path if path.startswith("/") else "/" + path)


def legal_value(key: str) -> str:
    val = (LEGAL.get(key) or "").strip()
    if not val:
        return LEGAL_PENDING
    if key == "hosting_privacy_url" and val.startswith("http"):
        return f"[{val}]({val})"
    return val


def apply_legal_placeholders(text: str) -> str:
    def repl(match: re.Match) -> str:
        return legal_value(match.group(1))

    return re.sub(r"\{\{legal\.([a-z_]+)\}\}", repl, text)

AFFILIATE_HINTS = {
    "entkalker": "Entkalker, den der Gerätehersteller für dein Modell vorsieht",
    "wasserfilter": "Passender Wasserfilter bzw. Filterpatrone für deinen Wassertank",
    "haertestreifen": "Teststreifen für die Gesamthärte des Leitungswassers",
    "regeneriersalz": "Spezialsalz für Haushaltsgeschirrspüler (kein Speisesalz)",
    "klarspueler": "Klarspüler für Haushaltsgeschirrspüler",
    "reiniger-tabs": "Reiniger oder Tabs, die für deinen Geschirrspüler geeignet sind",
    "reinigungstabletten": "Reinigungstabletten laut Anleitung deines Kaffeevollautomaten",
}


def load_template(name: str) -> str:
    return (TEMPLATES / name).read_text(encoding="utf-8")


def render_template(name: str, **ctx) -> str:
    text = load_template(name)
    # Nested includes: {% include "x.html" %}
    def include(match: re.Match) -> str:
        inc = load_template(match.group(1))
        return inc

    text = re.sub(r'{%\s*include\s+"([^"]+)"\s*%}', include, text)

    def repl_if(match: re.Match) -> str:
        key, body = match.group(1), match.group(2)
        return body if ctx.get(key) else ""

    text = re.sub(
        r"{%\s*if\s+(\w+)\s*%}(.*?){%\s*endif\s*%}",
        repl_if,
        text,
        flags=re.S,
    )

    def repl_var(match: re.Match) -> str:
        key = match.group(1).strip()
        val = ctx.get(key, "")
        return "" if val is None else str(val)

    return re.sub(r"{{\s*([a-zA-Z0-9_]+)\s*}}", repl_var, text)


def parse_front_matter(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        return {}, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}, text
    meta: dict = {}
    for line in parts[1].splitlines():
        line = line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, val = line.split(":", 1)
        meta[key.strip()] = val.strip().strip('"').strip("'")
    return meta, parts[2].lstrip("\n")


def affiliate_block(slot: str) -> str:
    hint = AFFILIATE_HINTS.get(slot, "Passendes Pflegeprodukt laut Herstellerangabe")
    return (
        f'<aside class="product-hint" data-affiliate-slot="{html.escape(slot)}">\n'
        f'  <p class="product-hint__kicker">Produkthinweis</p>\n'
        f"  <p>Die Seite ist derzeit privat und enthält keine Werbung "
        f"und keine Partnerlinks. Hier kann später ein Hinweis zu diesem "
        f"Produkttyp stehen: "
        f"<strong>{html.escape(hint)}</strong>.</p>\n"
        f"</aside>\n"
    )


def apply_shortcodes(text: str) -> str:
    return re.sub(
        r"\{\{affiliate:([a-z0-9-]+)\}\}",
        lambda m: affiliate_block(m.group(1)),
        text,
    )


def inline_md(text: str) -> str:
    text = html.escape(text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
    # unescape the href/text we just put in... actually we escaped first so
    # brackets were escaped. Do links before escape instead — handled in caller
    return text


def format_inline(text: str) -> str:
    # Extract links, code, then escape the rest
    placeholders = []

    def save(html_frag: str) -> str:
        placeholders.append(html_frag)
        return f"\x00P{len(placeholders) - 1}\x00"

    def links(m: re.Match) -> str:
        label, url = m.group(1), m.group(2)
        return save(f'<a href="{html.escape(url, quote=True)}">{format_inline(label)}</a>')

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", links, text)
    text = re.sub(
        r"`([^`]+)`",
        lambda m: save(f"<code>{html.escape(m.group(1))}</code>"),
        text,
    )
    text = html.escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", text)
    for i, frag in enumerate(placeholders):
        text = text.replace(f"\x00P{i}\x00", frag)
    return text


def markdown_to_html(src: str) -> str:
    src = apply_shortcodes(src)
    lines = src.splitlines()
    out: list[str] = []
    i = 0

    def flush_para(buf: list[str]) -> None:
        if buf:
            out.append("<p>" + format_inline(" ".join(buf)) + "</p>")
            buf.clear()

    para: list[str] = []
    while i < len(lines):
        line = lines[i]
        raw = line
        # already-inserted HTML blocks (shortcodes)
        if line.startswith("<aside") or line.startswith("<table") or line.startswith("<div"):
            flush_para(para)
            chunk = [line]
            # gather until closing tag of first element
            tag = re.match(r"<(/?)(\w+)", line)
            if tag and not line.strip().endswith("/>") and f"</{tag.group(2)}>" not in line:
                open_tag = tag.group(2)
                i += 1
                while i < len(lines):
                    chunk.append(lines[i])
                    if f"</{open_tag}>" in lines[i]:
                        break
                    i += 1
            out.append("\n".join(chunk))
            i += 1
            continue

        if line.strip() == "":
            flush_para(para)
            i += 1
            continue

        if line.startswith("### "):
            flush_para(para)
            out.append(f"<h3>{format_inline(line[4:])}</h3>")
            i += 1
            continue
        if line.startswith("## "):
            flush_para(para)
            out.append(f"<h2>{format_inline(line[3:])}</h2>")
            i += 1
            continue
        if line.startswith("# "):
            flush_para(para)
            out.append(f"<h1>{format_inline(line[2:])}</h1>")
            i += 1
            continue

        if line.strip() in ("---", "***"):
            flush_para(para)
            out.append("<hr>")
            i += 1
            continue

        if line.startswith("> "):
            flush_para(para)
            quotes = []
            while i < len(lines) and (lines[i].startswith("> ") or lines[i].startswith(">")):
                quotes.append(lines[i][2:] if lines[i].startswith("> ") else lines[i][1:])
                i += 1
            out.append("<blockquote><p>" + format_inline(" ".join(quotes)) + "</p></blockquote>")
            continue

        # table
        if "|" in line and i + 1 < len(lines) and re.match(r"^\s*\|?\s*:?-{3,}", lines[i + 1]):
            flush_para(para)

            def split_row(r: str) -> list[str]:
                r = r.strip()
                if r.startswith("|"):
                    r = r[1:]
                if r.endswith("|"):
                    r = r[:-1]
                return [c.strip() for c in r.split("|")]

            headers = split_row(line)
            i += 2
            rows = []
            while i < len(lines) and "|" in lines[i] and lines[i].strip():
                rows.append(split_row(lines[i]))
                i += 1
            thead = "".join(f"<th>{format_inline(h)}</th>" for h in headers)
            body = []
            for row in rows:
                tds = "".join(f"<td>{format_inline(c)}</td>" for c in row)
                body.append(f"<tr>{tds}</tr>")
            out.append(
                '<div class="table-wrap"><table><thead><tr>'
                + thead
                + "</tr></thead><tbody>"
                + "".join(body)
                + "</tbody></table></div>"
            )
            continue

        # lists
        ul = re.match(r"^[-*]\s+(.+)$", line)
        ol = re.match(r"^\d+\.\s+(.+)$", line)
        if ul or ol:
            flush_para(para)
            kind = "ul" if ul else "ol"
            out.append(f"<{kind}>")
            while i < len(lines):
                m = re.match(r"^[-*]\s+(.+)$", lines[i]) if kind == "ul" else re.match(
                    r"^\d+\.\s+(.+)$", lines[i]
                )
                if not m:
                    break
                out.append(f"<li>{format_inline(m.group(1))}</li>")
                i += 1
            out.append(f"</{kind}>")
            continue

        para.append(line.strip())
        i += 1

    flush_para(para)
    return "\n".join(out)


def parse_date(value: str | None) -> date:
    if not value:
        return SITE["build_date"]
    return datetime.strptime(value, "%Y-%m-%d").date()


def fmt_date(d: date) -> str:
    months = [
        "Januar", "Februar", "März", "April", "Mai", "Juni",
        "Juli", "August", "September", "Oktober", "November", "Dezember",
    ]
    return f"{d.day}. {months[d.month - 1]} {d.year}"


def load_markdown_entries(folder: Path) -> list[dict]:
    entries = []
    for path in sorted(folder.glob("*.md")):
        meta, body = parse_front_matter(path.read_text(encoding="utf-8"))
        slug = meta.get("slug") or path.stem
        pub = parse_date(meta.get("date"))
        upd = parse_date(meta.get("updated") or meta.get("date"))
        entries.append(
            {
                "title": meta.get("title", slug),
                "description": meta.get("description", ""),
                "slug": slug,
                "url": f"/{slug}/",
                "date": pub,
                "updated": upd,
                "date_fmt": fmt_date(pub),
                "updated_fmt": fmt_date(upd),
                "body_html": markdown_to_html(apply_legal_placeholders(body)),
                "word_count": len(re.findall(r"\w+", body, flags=re.UNICODE)),
                "order": int(meta["order"]) if meta.get("order") else 99,
            }
        )
    return entries


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"  wrote {path.relative_to(OUT)}")


def nav_html(current: str) -> str:
    items = [
        ("/", "Start", current == "home"),
        ("/rechner/", "Härte-Rechner", current == "rechner"),
        ("/#ratgeber", "Ratgeber", current == "article"),
        ("/hinweise/", "Hinweise", current == "hinweise"),
    ]
    bits = []
    for href, label, active in items:
        cls = ' class="is-active"' if active else ""
        aria = ' aria-current="page"' if active else ""
        bits.append(f'<a href="{href}"{cls}{aria}>{label}</a>')
    return "\n          ".join(bits)


def article_list_html(articles: list[dict], limit: int | None = None) -> str:
    items = articles[:limit] if limit else articles
    parts = ['<ul class="article-list">']
    for a in items:
        parts.append(
            "<li>"
            f'<a href="{a["url"]}">'
            f'<span class="article-list__title">{html.escape(a["title"])}</span>'
            f'<span class="article-list__desc">{html.escape(a["description"])}</span>'
            f'<span class="article-list__meta">{a["date_fmt"]}</span>'
            "</a></li>"
        )
    parts.append("</ul>")
    return "\n".join(parts)


def wrap_page(*, title: str, description: str, current: str, content: str, extra_head: str = "", canonical: str = "/") -> str:
    year = SITE["build_date"].year
    full_title = title if title == SITE["name"] else f"{title} – {SITE['name']}"
    return render_template(
        "base.html",
        site_name=SITE["name"],
        site_tagline=SITE["tagline"],
        page_title=html.escape(full_title),
        meta_description=html.escape(description),
        nav=nav_html(current),
        content=content,
        extra_head=extra_head,
        year=year,
        canonical=abs_url(canonical),
        show_impressum="1" if SITE.get("show_impressum") else "",
        goatcounter=SITE.get("goatcounter") or "",
        goatcounter_url=(
            html.escape(
                f"https://{SITE['goatcounter']}.goatcounter.com/count",
                quote=True,
            )
            if SITE.get("goatcounter")
            else ""
        ),
        google_site_verification=html.escape(
            SITE.get("google_site_verification") or "", quote=True
        ),
    )


def build() -> None:
    load_site_config()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    if STATIC.exists():
        for item in STATIC.iterdir():
            dest = OUT / item.name
            if item.is_dir():
                shutil.copytree(item, dest)
            else:
                shutil.copy2(item, dest)

    articles = load_markdown_entries(CONTENT / "articles")
    articles.sort(key=lambda a: (a["order"], a["date"]))
    pages = {e["slug"]: e for e in load_markdown_entries(CONTENT / "pages")}
    if not SITE.get("show_impressum"):
        pages.pop("impressum", None)

    print("Building Kalkkompass …")
    for a in articles:
        print(f"  article {a['slug']}: {a['word_count']} words")

    # Homepage
    home_inner = render_template(
        "home.html",
        article_list=article_list_html(articles),
        site_name=SITE["name"],
        site_tagline=SITE["tagline"],
    )
    write(
        OUT / "index.html",
        wrap_page(
            title=SITE["name"],
            description=SITE["description"],
            current="home",
            content=home_inner,
            extra_head='<script defer src="/rechner.js"></script>',
            canonical="/",
        ),
    )

    # Standalone calculator page (same widget)
    calc_inner = render_template("rechner.html")
    write(
        OUT / "rechner" / "index.html",
        wrap_page(
            title="Wasserhärte-Rechner",
            description=(
                "Wasserhärte umrechnen und den Härtebereich nach dem "
                "Wasch- und Reinigungsmittelgesetz bestimmen."
            ),
            current="rechner",
            content=calc_inner,
            extra_head='<script defer src="/rechner.js"></script>',
            canonical="/rechner/",
        ),
    )

    for a in articles:
        inner = render_template(
            "article.html",
            title=html.escape(a["title"]),
            description=html.escape(a["description"]),
            date_fmt=a["date_fmt"],
            updated_fmt=a["updated_fmt"],
            show_updated="1" if a["updated"] != a["date"] else "",
            body=a["body_html"],
        )
        write(
            OUT / a["slug"] / "index.html",
            wrap_page(
                title=a["title"],
                description=a["description"] or a["title"],
                current="article",
                content=inner,
                canonical=a["url"],
            ),
        )

    page_current = {
        "impressum": "impressum",
        "datenschutz": "datenschutz",
        "hinweise": "hinweise",
    }
    for slug, entry in pages.items():
        inner = render_template(
            "page.html",
            title=html.escape(entry["title"]),
            body=entry["body_html"],
        )
        write(
            OUT / slug / "index.html",
            wrap_page(
                title=entry["title"],
                description=entry["description"] or entry["title"],
                current=page_current.get(slug, "page"),
                content=inner,
                canonical=f"/{slug}/",
            ),
        )

    # sitemap + rss + robots
    urls = ["/"] + ["/rechner/"] + [a["url"] for a in articles] + [f"/{s}/" for s in pages]
    urlset = []
    for u in urls:
        urlset.append(f"  <url><loc>{abs_url(u)}</loc></url>")
    write(
        OUT / "sitemap.xml",
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urlset)
        + "\n</urlset>\n",
    )

    items = []
    for a in reversed(articles):
        items.append(
            "    <item>\n"
            f"      <title>{html.escape(a['title'])}</title>\n"
            f"      <link>{abs_url(a['url'])}</link>\n"
            f"      <guid>{abs_url(a['url'])}</guid>\n"
            f"      <pubDate>{a['date'].strftime('%a, %d %b %Y')} 00:00:00 +0100</pubDate>\n"
            f"      <description>{html.escape(a['description'])}</description>\n"
            "    </item>"
        )
    write(
        OUT / "feed.xml",
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0">\n'
        "  <channel>\n"
        f"    <title>{html.escape(SITE['name'])}</title>\n"
        f"    <link>{abs_url('/')}</link>\n"
        f"    <description>{html.escape(SITE['description'])}</description>\n"
        f"    <language>de-de</language>\n"
        + "\n".join(items)
        + "\n  </channel>\n</rss>\n",
    )
    write(
        OUT / "robots.txt",
        "User-agent: *\nAllow: /\nSitemap: " + abs_url("/sitemap.xml") + "\n",
    )
    print("Done.")


if __name__ == "__main__":
    build()
