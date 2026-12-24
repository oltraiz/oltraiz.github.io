"""Render the static site and check local references. Requires Python 3.10+."""
import argparse
import calendar
import hashlib
import html
import json
import posixpath
import re
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
DOCS = ROOT / "docs"
DOMAIN = "https://www.oltraiz.com/"


def read(path):
    return path.read_text(encoding="utf-8")


def render(template, values):
    return re.sub(r"{{(\w+)}}", lambda m: values[m[1]], template)


def organization(company, english):
    brand = company["brand"]
    data = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": brand + " Inc." if english else "株式会社" + brand,
        "alternateName": brand,
        "url": DOMAIN,
        "logo": DOMAIN + "assets/icons/icon-512.png",
        "address": {
            "@type": "PostalAddress",
            "postalCode": company["postal"],
            "addressRegion": company["region"],
            "addressLocality": company["city"],
            "streetAddress": company["street"],
            "addressCountry": "JP",
        },
    }
    return json.dumps(data, ensure_ascii=False).replace("<", r"\u003c")


def generate():
    company = json.loads(read(SRC / "company.json"))
    values = {k: html.escape(v) for k, v in company.items()}
    founded = date.fromisoformat(company["established"] + "-01")
    values["date_ja"] = f"{founded.year}年{founded.month}月"
    values["date_en"] = f"{calendar.month_name[founded.month]} {founded.year}"
    for ext in ("js", "css"):
        content = read(DOCS / f"assets/{ext}/site.{ext}")
        values[ext + "_version"] = hashlib.sha256(content.encode()).hexdigest()[:8]

    parts = SRC / "partials"
    logo = read(parts / "logo.svg")
    for variant, ink, accent in (
        ("white", "#ffffff", "#829ff0"),
        ("black", "#000000", "#5579e9"),
    ):
        svg = render(logo, dict(values, ink=ink, accent=accent))
        if variant == "white":
            values["logo_version"] = hashlib.sha256(svg.encode()).hexdigest()[:8]
        yield DOCS / f"assets/img/logo-{variant}.svg", svg
    # Keep legacy product URLs working in both languages.
    redirect = read(parts / "redirect.html")
    for prefix, lang in (("", "ja"), ("en/", "en")):
        for slug in ("products", "products/ebisu", "products/ebisu/features", "products/tenjin"):
            output = DOCS / prefix / "pages" / slug / "index.html"
            target = prefix + "pages/services"
            relative = posixpath.relpath(target, output.parent.relative_to(DOCS).as_posix())
            yield output, render(redirect, dict(values, lang=lang, target=relative + "/index.html",
                                                canonical=DOMAIN + target + "/"))

    for page in sorted((SRC / "templates").rglob("*.html")):
        path = page.relative_to(SRC / "templates").as_posix()
        english = path.startswith("en/")
        lang = "en" if english else "ja"
        route = path.removeprefix("en/").removesuffix("index.html")
        home = "en/" if english else ""

        def link(target):
            # 404 can be served at any depth.
            if path == "404.html":
                return "/" + target
            relative = posixpath.relpath(target or ".", posixpath.dirname(path) or ".")
            return relative if target.endswith(".html") else relative + "/"

        alternate = route if english else "en/" + route
        context = dict(values, root=link(""), home=link(home),
                       alternate=link("en/" if path == "404.html" else alternate),
                       organization=organization(company, english))
        for key in ("news", "about", "services"):
            current = route == f"pages/{key}/"
            context["active_" + key] = ' class="cur" aria-current="page"' if current else ""
        for part in ("header", "footer", "cta"):
            template = read(parts / f"{part}.{lang}.html").rstrip()
            template = re.sub(r"{{base}}(pages/\w+/)", lambda m: link(home + m[1]), template)
            context[part] = render(template, context)
        yield DOCS / path, render(read(page), context)


class References(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.ids = set()
        self.urls = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        for key in ("src", "href"):
            if attrs.get(key):
                self.urls.append(attrs[key])
        if tag == "meta" and attrs.get("http-equiv", "").lower() == "refresh":
            self.urls.append(attrs["content"].split("=", 1)[1])


def check_links():
    pages = {p: References(read(p)) for p in DOCS.rglob("*.html")}
    errors = []
    for page, refs in pages.items():
        for href in refs.urls:
            url = urlsplit("/" + href[len(DOMAIN):] if href.startswith(DOMAIN) else href)
            if url.scheme or url.netloc:
                continue
            target = page
            if url.path:
                base = DOCS if url.path.startswith("/") else page.parent
                target = (base / url.path.lstrip("/")).resolve()
                if target.is_dir():
                    target /= "index.html"
            if not target.is_relative_to(DOCS) or not target.is_file():
                errors.append(f"{page.relative_to(DOCS)}: missing {href}")
            elif url.fragment and target in pages and url.fragment not in pages[target].ids:
                errors.append(f"{page.relative_to(DOCS)}: unknown anchor {href}")
    for item in ElementTree.parse(DOCS / "sitemap.xml").iterfind(".//{*}loc"):
        path = DOCS / item.text.removeprefix(DOMAIN)
        if (path / "index.html" if path.is_dir() else path) not in pages:
            errors.append(f"Invalid sitemap URL: {item.text}")
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Verify without writing")
    args = parser.parse_args()
    errors = []
    for path, content in generate():
        if path.exists() and read(path) == content:
            continue
        if args.check:
            errors.append(f"Out of date: {path.relative_to(ROOT)}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8", newline="\n")
    errors.extend(check_links())
    if errors:
        raise SystemExit("\n".join(errors))
    print("OK: generated files, internal links and sitemap")


if __name__ == "__main__":
    main()
