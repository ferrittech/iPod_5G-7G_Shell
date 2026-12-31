#!/usr/bin/env python3
"""Build Ferrit Tech's static project pages from every public owned repository."""
from __future__ import annotations

import argparse
import html
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

import bleach
import yaml
from bs4 import BeautifulSoup
from markdown_it import MarkdownIt

OWNER = "ferrittech"
SITE_REPO = "ferrittech.github.io"
SITE_URL = "https://ferrittech.github.io"
API_BASE = "https://api.github.com"
DOWNLOAD_EXTENSIONS = {
    ".stl", ".step", ".stp", ".3mf", ".obj", ".amf", ".f3d", ".f3z",
    ".dxf", ".dwg", ".svg", ".pdf", ".zip", ".7z", ".rar", ".gcode",
    ".ino", ".hex", ".uf2", ".bin", ".3dm", ".blend", ".scad", ".fcstd",
}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif", ".bmp"}
ALLOWED_TAGS = set(bleach.sanitizer.ALLOWED_TAGS) | {
    "p", "h1", "h2", "h3", "h4", "h5", "h6", "img", "hr", "br",
    "pre", "code", "blockquote", "ul", "ol", "li", "table", "thead",
    "tbody", "tr", "th", "td", "del", "sup", "sub", "details", "summary",
}
ALLOWED_ATTRIBUTES = {
    "*": ["id"],
    "p": ["align"],
    "a": ["href", "title", "target", "rel"],
    "img": ["src", "alt", "title", "width", "height", "loading"],
    "code": ["class"],
    "pre": ["class"],
    "th": ["align"],
    "td": ["align"],
}
MD = MarkdownIt("commonmark", {"html": True, "breaks": False, "linkify": False}).enable(
    ["table", "strikethrough"]
)


def log(message: str) -> None:
    print(message, flush=True)


def run(args: list[str], cwd: Path | None = None, timeout: int = 240) -> str:
    result = subprocess.run(args, cwd=cwd, check=True, text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, timeout=timeout)
    return result.stdout.strip()


def api_get(url: str) -> tuple[object, str | None]:
    request = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "FerritTech-Static-Site-Builder",
    })
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8")), response.headers.get("Link")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:500]
        raise RuntimeError(f"GitHub API returned HTTP {exc.code}: {detail}") from exc


def list_public_repositories() -> list[dict]:
    url = f"{API_BASE}/users/{OWNER}/repos?type=owner&per_page=100&sort=created&direction=asc"
    repositories: list[dict] = []
    while url:
        data, link_header = api_get(url)
        if not isinstance(data, list):
            raise RuntimeError("Unexpected GitHub repository-list response")
        repositories.extend(data)
        next_url = None
        if link_header:
            for part in link_header.split(","):
                if 'rel="next"' in part:
                    match = re.search(r"<([^>]+)>", part)
                    if match:
                        next_url = match.group(1)
        url = next_url
    return [r for r in repositories if not r.get("private") and not r.get("disabled")
            and r.get("owner", {}).get("login", "").lower() == OWNER.lower()
            and r.get("name") != SITE_REPO]


def slugify(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    value = re.sub(r"-+", "-", value).strip("-")
    return value or "project"


def raw_url(owner: str, repo: str, branch: str, path: str) -> str:
    encoded = "/".join(urllib.parse.quote(part, safe="-._~()") for part in path.split("/"))
    return f"https://raw.githubusercontent.com/{owner}/{repo}/{urllib.parse.quote(branch, safe='/-._~')}/{encoded}"


def blob_url(owner: str, repo: str, branch: str, path: str) -> str:
    encoded = "/".join(urllib.parse.quote(part, safe="-._~()") for part in path.split("/"))
    return f"https://github.com/{owner}/{repo}/blob/{urllib.parse.quote(branch, safe='/-._~')}/{encoded}"


def resolve_repo_url(value: str, repo: dict, readme_path: str, image: bool = False) -> str:
    value = value.strip()
    if not value or value.startswith(("#", "data:", "mailto:", "tel:")):
        return value
    parsed = urllib.parse.urlsplit(value)
    if parsed.scheme or parsed.netloc:
        return value
    path = urllib.parse.unquote(parsed.path)
    if path.startswith("/"):
        target = posixpath.normpath(path.lstrip("/"))
    else:
        target = posixpath.normpath(posixpath.join(posixpath.dirname(readme_path), path))
    if target == ".." or target.startswith("../"):
        return value
    url = (raw_url if image else blob_url)(repo["owner"], repo["name"], repo["branch"], target)
    return url + (("?" + parsed.query) if parsed.query else "") + (("#" + parsed.fragment) if parsed.fragment else "")


def parse_frontmatter(markdown: str) -> tuple[dict, str]:
    if not markdown.startswith("---"):
        return {}, markdown
    match = re.match(r"\A---\s*\r?\n(.*?)\r?\n---\s*(?:\r?\n|$)", markdown, re.S)
    if not match:
        return {}, markdown
    try:
        metadata = yaml.safe_load(match.group(1)) or {}
        if not isinstance(metadata, dict):
            metadata = {}
    except yaml.YAMLError as exc:
        log(f"  WARNING: invalid YAML frontmatter ignored: {exc}")
        metadata = {}
    return metadata, markdown[match.end():]


def get_repo_files(repo_dir: Path) -> list[str]:
    output = run(["git", "ls-tree", "-r", "--name-only", "HEAD"], cwd=repo_dir)
    return [line for line in output.splitlines() if line]


def get_file(repo_dir: Path, path: str) -> str:
    return run(["git", "show", f"HEAD:{path}"], cwd=repo_dir, timeout=90)


def find_readme(files: list[str]) -> str | None:
    candidates = [p for p in files if "/" not in p and p.lower().startswith("readme")]
    for preferred in ("README.md", "README.MD", "readme.md", "README", "readme"):
        if preferred in candidates:
            return preferred
    return next((p for p in candidates if Path(p).suffix.lower() in {".md", ".markdown", ""}), None)


def plain_text(markup: str) -> str:
    return re.sub(r"\s+", " ", BeautifulSoup(markup, "html.parser").get_text(" ")).strip()


def render_markdown(markdown: str, repo: dict, readme_path: str) -> str:
    rendered = MD.render(markdown)
    soup = BeautifulSoup(rendered, "html.parser")
    # README HTML is allowed; drop active content together with its text before sanitising.
    for unsafe in soup.find_all(["script", "style", "iframe", "object", "template", "noscript"]):
        unsafe.decompose()
    used_ids: set[str] = set()
    # README contents links use GitHub anchor names; remember which page ID each one means.
    github_ids: dict[str, str] = {}
    github_counts: dict[str, int] = {}
    for heading in soup.find_all(re.compile(r"^h[1-6]$")):
        base = slugify(heading.get_text(" ", strip=True))
        candidate = base
        number = 2
        while candidate in used_ids:
            candidate = f"{base}-{number}"
            number += 1
        used_ids.add(candidate)
        heading["id"] = candidate
        name = re.sub(r"[^\w\- ]", "", heading.get_text().strip().lower()).replace(" ", "-")
        seen = github_counts.get(name, 0)
        github_counts[name] = seen + 1
        github_ids[f"{name}-{seen}" if seen else name] = candidate
    for image in soup.find_all("img"):
        source = image.get("src", "")
        image["src"] = resolve_repo_url(source, repo, readme_path, image=True)
        image["loading"] = "lazy"
    for anchor in soup.find_all("a", href=True):
        fragment = urllib.parse.unquote(anchor["href"][1:]) if anchor["href"].startswith("#") else None
        if fragment in github_ids:
            anchor["href"] = "#" + github_ids[fragment]
            continue
        anchor["href"] = resolve_repo_url(anchor["href"], repo, readme_path, image=False)
        if anchor["href"].startswith("http"):
            anchor["target"] = "_blank"
            anchor["rel"] = "noopener noreferrer"
    clean = bleach.clean(str(soup), tags=ALLOWED_TAGS, attributes=ALLOWED_ATTRIBUTES,
                         protocols={"http", "https", "mailto", "tel"}, strip=True)
    return clean


ART_PATTERN = re.compile(r"(?:_v(\d+\.\d+))?-(ne|top)\.svg$", re.I)

# Shown on the version selector. Keep in step with the shell README.
VERSION_INFO = {"iPod_5G-7G_Shell": {
    "5.2": {"label": "V5.2", "text": "The 17 mm shell, with room for an optional AirTag (2nd gen) powered by the iPod battery. The internal layout can be reshuffled, which makes it more forgiving to put together.",
            "specs": [("Thickness", "17 mm"), ("AirTag", "Optional, 2nd gen"), ("Layout", "Can be reshuffled"), ("Assembly", "More forgiving fit. AirTag adds a regulator, capacitors and speaker rebuild")]},
    "5.1": {"label": "V5.1", "text": "The slimmer 14 mm base shell. Same USB-C, Bluetooth and haptics, without AirTag support.",
            "specs": [("Thickness", "14 mm"), ("AirTag", "Not supported"), ("Layout", "Base layout"), ("Assembly", "No AirTag wiring, but a tighter fit")]},
}}


def discover_art(files: list[str]) -> dict:
    """Pick the NE (menu) and Top (guide) SVGs by filename; images/ wins over other folders."""
    found: dict = {"ne": {}, "top": {}}
    for path in sorted(files, key=lambda p: (not p.lower().startswith("images/"), p.lower())):
        match = ART_PATTERN.search(path)
        if match:
            found[match.group(2).lower()].setdefault(match.group(1) or "", path)
    return found


def latest(versions: dict) -> str:
    if not versions:
        return ""
    return versions[max(versions, key=lambda v: tuple(int(n) for n in v.split(".")) if v else (0,))]


def version_selector(project: dict) -> str:
    repo, art = project["repo"], project["art_ne"]
    info = VERSION_INFO.get(repo) or {v: {"label": f"V{v}", "text": "", "specs": []} for v in art if v}
    if len(info) < 2:
        return ""
    order = sorted(info, key=lambda v: tuple(int(n) for n in v.split(".")), reverse=True)
    buttons = slides = panels = ""
    for index, version in enumerate(order):
        entry, label = info[version], html.escape(info[version]["label"])
        source = art.get(version) or ("/assets/shell-linework.svg" if repo == "iPod_5G-7G_Shell" and version == "5.2" else "")
        picture = (f'<img src="{html.escape(source, quote=True)}" alt="{label} drawing">' if source
                   else f'<span class="art-missing">{label} drawing coming soon</span>')
        buttons += f'<button type="button" data-v="{index}" aria-pressed="{str(index == 0).lower()}">{label}</button>'
        slides += f"<div>{picture}</div>"
        rows = "".join(f"<div><dt>{html.escape(k)}</dt><dd>{html.escape(t)}</dd></div>" for k, t in entry["specs"])
        panels += f'<div class="vpanel"{"" if index == 0 else " hidden"}><p>{html.escape(entry["text"])}</p><dl>{rows}</dl></div>'
    return (f'<section class="vsel"><div class="vstage"><div class="vtrack">{slides}</div></div>'
            f'<div><div class="vbtns" role="group" aria-label="Shell version">{buttons}</div><div aria-live="polite">{panels}</div></div></section>'
            '<script src="/versions.js" defer></script>')


def make_project(repo_info: dict, repo_dir: Path, files: list[str], slug: str) -> dict | None:
    readme_path = find_readme(files)
    if not readme_path:
        log(f"  SKIP {repo_info['name']}: no root README found")
        return None
    try:
        if (repo_dir / ".git").exists():
            markdown = get_file(repo_dir, readme_path)
        else:
            markdown = (repo_dir / readme_path).read_text(encoding="utf-8")
    except (subprocess.CalledProcessError, OSError) as exc:
        raise RuntimeError(f"README was found but could not be read for {repo_info['name']}: {exc}") from exc
    if not markdown.strip():
        log(f"  SKIP {repo_info['name']}: README is empty")
        return None

    metadata, body_md = parse_frontmatter(markdown)
    if metadata.get("exclude") is True or metadata.get("website") is False:
        log(f"  SKIP {repo_info['name']}: excluded by README metadata")
        return None

    soup = BeautifulSoup(MD.render(body_md), "html.parser")
    readme_title = soup.find("h1")
    title = str(metadata.get("title") or (readme_title.get_text(" ", strip=True) if readme_title else repo_info["name"].replace("_", " ").replace("-", " "))).strip()
    if readme_title and readme_title.get_text(" ", strip=True).casefold() == title.casefold():
        readme_title.decompose()
        body_md = re.sub(r"\A\s*#\s+[^\n]+\s*\n", "", body_md, count=1)
    first_paragraph = next((p.get_text(" ", strip=True) for p in soup.find_all("p") if p.get_text(" ", strip=True)), "")
    description = str(metadata.get("description") or repo_info.get("description") or first_paragraph or f"{title} by Ferrit Tech.").strip()
    description = re.sub(r"\s+", " ", description)[:300]
    category = str(metadata.get("category") or "Project").strip()
    repo = {"owner": OWNER, "name": repo_info["name"], "branch": repo_info["default_branch"]}
    cover_path = str(metadata.get("cover") or "").strip()
    if not cover_path:
        first_image = soup.find("img")
        if first_image:
            cover_path = first_image.get("src", "")
    image_paths = [p for p in files if Path(p).suffix.lower() in IMAGE_EXTENSIONS
                   and not p.startswith((".github/", "node_modules/", "dist/"))]
    image_paths.sort(key=lambda p: (0 if p.lower().startswith(("images/", "photos/", "img/")) else 1, p.lower()))
    if cover_path:
        if not (urllib.parse.urlsplit(cover_path).scheme or urllib.parse.urlsplit(cover_path).netloc):
            clean_cover_path = posixpath.normpath(cover_path.lstrip("/"))
            if clean_cover_path not in files:
                log(f"  WARNING: cover image '{cover_path}' not found in {repo_info['name']}; using automatic selection")
                cover_path = ""
        if cover_path:
            cover = resolve_repo_url(cover_path, repo, readme_path, image=True)
        else:
            cover = ""
    else:
        fallback = next((p for p in files if Path(p).name.lower() in {"linework.png", "cover.png", "cover.jpg", "thumbnail.png"}), None)
        fallback = fallback or (image_paths[0] if image_paths else None)
        cover = raw_url(OWNER, repo_info["name"], repo_info["default_branch"], fallback) if fallback else ""

    content_html = render_markdown(body_md, repo, readme_path)
    art = discover_art(files)
    art_files: dict[str, str] = {}

    def publish(path: str) -> str:
        if not path:
            return ""
        name = f"{slug}/{Path(path).name}"
        art_files[name] = (repo_dir / path).read_text(encoding="utf-8") if not (repo_dir / ".git").exists() else get_file(repo_dir, path)
        return "/art/" + urllib.parse.quote(name)

    art_ne = {version: publish(path) for version, path in art["ne"].items()}
    art_top = publish(latest(art["top"]))
    image_paths = [p for p in image_paths if not ART_PATTERN.search(p)]
    referenced_images = {img.get("src", "") for img in soup.find_all("img")}
    gallery_paths = []
    for path in image_paths:
        if len(gallery_paths) >= 18:
            break
        path_url = raw_url(OWNER, repo_info["name"], repo_info["default_branch"], path)
        if path_url != cover and path not in referenced_images:
            gallery_paths.append({"name": Path(path).stem.replace("_", " ").replace("-", " "),
                                  "path": path, "url": path_url})
    downloadable = []
    for path in files:
        suffix = Path(path).suffix.lower()
        if suffix in DOWNLOAD_EXTENSIONS and not path.startswith((".github/", "node_modules/")):
            downloadable.append({"name": Path(path).name, "path": path,
                                 "url": raw_url(OWNER, repo_info["name"], repo_info["default_branch"], path),
                                 "category": file_category(suffix)})
    downloadable.sort(key=lambda item: (item["category"], item["path"].lower()))
    return {
        "repo": repo_info["name"], "title": title, "description": description,
        "category": category, "slug": slug, "url": f"/projects/{slug}/",
        "art_ne": art_ne, "art_top": art_top, "art_files": art_files,
        "cover": cover, "branch": repo_info["default_branch"],
        "pushed_at": repo_info.get("pushed_at", ""), "html": content_html,
        "downloads": downloadable, "gallery": gallery_paths,
        "github": f"https://github.com/{OWNER}/{repo_info['name']}",
        "order": int(metadata.get("order", 9999)) if str(metadata.get("order", 9999)).lstrip("-").isdigit() else 9999,
    }


def file_category(extension: str) -> str:
    if extension in {".stl", ".3mf", ".obj", ".amf", ".gcode"}:
        return "3D-printing files"
    if extension in {".step", ".stp", ".f3d", ".f3z", ".dxf", ".dwg", ".3dm", ".blend", ".scad", ".fcstd"}:
        return "CAD and design files"
    if extension == ".pdf":
        return "Documents"
    if extension in {".zip", ".7z", ".rar"}:
        return "Archives"
    return "Other files"


def project_page(project: dict) -> str:
    title = html.escape(project["title"])
    description = html.escape(project["description"], quote=True)
    canonical = SITE_URL + project["url"]
    box = project.get("art_top") or project["cover"]
    cover = (f'<img class="project-cover{" project-art" if project.get("art_top") else ""}" src="{html.escape(box, quote=True)}" alt="{title}" loading="eager">'
             if box else '<div class="project-cover project-cover-empty" aria-hidden="true"></div>')
    gallery_html = ""
    if project.get("gallery"):
        figures = "".join(
            f'<figure><a href="{html.escape(item["url"], quote=True)}" target="_blank" rel="noopener noreferrer">'
            f'<img src="{html.escape(item["url"], quote=True)}" alt="{html.escape(item["name"], quote=True)}" loading="lazy"></a>'
            f'<figcaption>{html.escape(item["name"])}</figcaption></figure>'
            for item in project["gallery"]
        )
        gallery_html = f'<section class="project-gallery"><div class="section-kicker">MORE VIEWS</div><h2>Project images</h2><div class="project-gallery-grid">{figures}</div></section>'
    downloads_html = ""
    if project["downloads"]:
        groups: dict[str, list[dict]] = {}
        for item in project["downloads"]:
            groups.setdefault(item["category"], []).append(item)
        blocks = []
        for category, items in groups.items():
            links = "".join(
                f'<li><a href="{html.escape(item["url"], quote=True)}" target="_blank" rel="noopener noreferrer">'
                f'<span>{html.escape(item["name"])}</span><small>{html.escape(item["path"])}</small></a></li>'
                for item in items
            )
            blocks.append(f'<section class="download-group"><h3>{html.escape(category)}</h3><ul>{links}</ul></section>')
        downloads_html = '<section id="downloads" class="project-downloads" aria-labelledby="downloads-title"><div class="section-kicker">FILES &amp; RESOURCES</div><h2 id="downloads-title">Downloads</h2>' + "".join(blocks) + "</section>"
    schema = {
        "@context": "https://schema.org", "@type": "CreativeWork",
        "name": project["title"], "description": project["description"],
        "url": canonical, "author": {"@type": "Organization", "name": "Ferrit Tech", "url": SITE_URL + "/"},
        "publisher": {"@type": "Organization", "name": "Ferrit Tech", "url": SITE_URL + "/"},
        "isBasedOn": project["github"],
    }
    schema_json = json.dumps(schema, ensure_ascii=False).replace("</", "<\\/")
    return f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title} | Ferrit Tech</title><meta name="description" content="{description[:160]}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="article"><meta property="og:site_name" content="Ferrit Tech">
<meta property="og:title" content="{title} | Ferrit Tech"><meta property="og:description" content="{description[:200]}">
<meta property="og:url" content="{canonical}">
{f'<meta property="og:image" content="{html.escape(project["cover"], quote=True)}">' if project['cover'] else ''}
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{title} | Ferrit Tech"><meta name="twitter:description" content="{description[:200]}">
<script type="application/ld+json">{schema_json}</script>
<link rel="icon" href="/assets/icon.svg"><link rel="stylesheet" href="/style.css?v=22">
</head><body class="project-page">
<header><div class="wrap"><a class="logo" href="/"><img class="wm" src="/assets/04155c7e.png" alt="Ferrit Tech"></a><nav><a href="/#home">Home</a><a href="/#pick">Project Guides</a><a href="/#gallery">Gallery</a><a href="/#support">Support</a><a href="/#contact">Contact</a></nav><a class="mark" href="/" aria-label="Home"><img class="em" src="/assets/9af0fc93.png" alt=""></a></div></header>
<main class="project-main">
<div class="project-breadcrumb"><a href="/#projects">Projects</a><span>/</span><span>{title}</span></div>
<section class="project-hero{" has-versions" if version_selector(project) else ""}"><div class="project-hero-copy"><div class="project-kicker">{html.escape(project['category'])} <span>·</span> FERRIT TECH</div><h1>{title}</h1><p>{description}</p><div class="project-actions"><a class="project-primary" href="#guide">Read the guide</a>{'<a href="#downloads">Get the files</a>' if downloads_html else ""}<a class="project-primary" href="{html.escape(project['github'], quote=True)}" target="_blank" rel="noopener noreferrer">View repository <span>↗</span></a><a href="/#projects">All projects</a></div></div><div class="project-hero-media">{cover}</div></section>
{version_selector(project)}
<div class="project-layout" id="guide"><article class="project-markdown">{project['html']}</article><aside class="project-aside"><div class="aside-kicker">PROJECT SOURCE</div><a href="{html.escape(project['github'], quote=True)}" target="_blank" rel="noopener noreferrer">GitHub repository ↗</a><div class="aside-rule"></div><div class="aside-kicker">LAST UPDATED</div><p>{html.escape(project['pushed_at'][:10] or 'See repository')}</p></aside></div>
{downloads_html}
{gallery_html}
<div class="project-end"><a href="/#projects">← Back to all projects</a><a href="{html.escape(project['github'], quote=True)}" target="_blank" rel="noopener noreferrer">Open on GitHub ↗</a></div>
</main>
<footer class="end"><div class="end-in"><div class="end-base"><p>ferrit tech, Pretoria. Independent project, not affiliated with or authorised by Apple Inc.</p><nav aria-label="Footer"><a href="/#pick">Project guides</a><a href="/projects/ipod-5g-7g-shell/#downloads">Files</a><a href="/commissions/">Commissions</a><a href="/#contact">Contact</a><a href="https://github.com/ferrittech" target="_blank" rel="noopener noreferrer">GitHub</a></nav></div></div></footer>
</body></html>'''


def card_html(project: dict, href: str) -> str:
    drawing = latest(project.get("art_ne", {}))
    if not drawing and project.get("repo") == "iPod_5G-7G_Shell":
        drawing = "/assets/shell-linework.svg"
    image = (f'<img class="art" src="{html.escape(drawing, quote=True)}" alt="{html.escape(project["title"], quote=True)}" loading="lazy">'
             if drawing else '<div class="art art-empty" aria-hidden="true">Linework coming soon</div>')
    return (f'<a class="pt" href="{html.escape(href, quote=True)}">{image}'
            f'<b>{html.escape(project["title"])}</b><span>{html.escape(project["description"])}</span></a>')


def inject_project_cards(index_html: str, projects: list[dict]) -> str:
    project_cards = "".join(card_html(p, p["url"]) for p in projects)
    guide_cards = project_cards  # both menus open the same project page
    index_html, n1 = re.subn(r'(<div class="projects" id="list">).*?(</div>)',
                             lambda m: m.group(1) + project_cards + m.group(2), index_html, count=1, flags=re.S)
    index_html, n2 = re.subn(r'(<div class="choose" id="choose">).*?(</div>)',
                             lambda m: m.group(1) + guide_cards + m.group(2), index_html, count=1, flags=re.S)
    if n1 != 1 or n2 != 1:
        raise RuntimeError("Could not find the expected #list and #choose containers in index.html")
    return index_html


def build_sitemap(projects: list[dict], pages: tuple[str, ...] = ("/commissions/",)) -> str:
    ET.register_namespace("", "http://www.sitemaps.org/schemas/sitemap/0.9")
    ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    root = ET.Element(ns + "urlset")
    all_urls = [(SITE_URL + "/", "")] + [(SITE_URL + page, "") for page in pages] + [(SITE_URL + p["url"], p.get("pushed_at", "")) for p in projects]
    for loc, lastmod in all_urls:
        node = ET.SubElement(root, ns + "url")
        ET.SubElement(node, ns + "loc").text = loc
        if lastmod:
            ET.SubElement(node, ns + "lastmod").text = lastmod[:10]
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default=".")
    parser.add_argument("--output", default="dist")
    parser.add_argument("--fixture-dir", help="Use local repository fixtures instead of GitHub API (for tests)")
    args = parser.parse_args()
    source = Path(args.source).resolve()
    output = Path(args.output).resolve()
    if output.exists():
        shutil.rmtree(output)
    shutil.copytree(source, output, ignore=shutil.ignore_patterns(".git", ".github", "scripts", "tests", "dist", "__pycache__", ".pytest_cache"))
    (output / "projects").mkdir(parents=True, exist_ok=True)

    if args.fixture_dir:
        repo_infos = []
        for folder in sorted(Path(args.fixture_dir).iterdir()):
            if folder.is_dir():
                repo_infos.append({"name": folder.name, "default_branch": "main", "pushed_at": "2026-12-30T00:00:00Z",
                                   "description": f"Fixture repository {folder.name}", "_fixture_path": folder})
    else:
        repo_infos = list_public_repositories()

    log(f"Discovered {len(repo_infos)} public repositories owned by {OWNER} (website repository excluded).")
    work = output / ".repo-work"
    work.mkdir(exist_ok=True)
    projects: list[dict] = []
    used_slugs: set[str] = set()
    for info in repo_infos:
        name = info["name"]
        log(f"Processing {name}...")
        if args.fixture_dir:
            repo_dir = Path(info["_fixture_path"])
            files = sorted(str(p.relative_to(repo_dir)).replace(os.sep, "/") for p in repo_dir.rglob("*") if p.is_file())
        else:
            repo_dir = work / name
            if repo_dir.exists():
                shutil.rmtree(repo_dir)
            clone_url = f"https://github.com/{OWNER}/{name}.git"
            try:
                run(["git", "clone", "--quiet", "--depth", "1", "--filter=blob:none", "--no-checkout",
                     "--single-branch", "--branch", info["default_branch"], clone_url, str(repo_dir)], timeout=300)
                files = get_repo_files(repo_dir)
            except (subprocess.CalledProcessError, subprocess.TimeoutExpired, RuntimeError) as exc:
                raise RuntimeError(f"Unable to inspect public repository {name}; refusing to publish an incomplete project catalogue: {exc}") from exc
        base_slug = slugify(name)
        slug = base_slug
        suffix = 2
        while slug in used_slugs:
            slug = f"{base_slug}-{suffix}"
            suffix += 1
        used_slugs.add(slug)
        project = make_project(info, repo_dir, files, slug)
        if project:
            projects.append(project)
            log(f"  OK: /projects/{slug}/ ({len(project['downloads'])} downloadable files)")

    # Preserve the existing primary iPod shell guide as the first project, then sort by metadata/name.
    projects.sort(key=lambda p: (0 if p["repo"] == "iPod_5G-7G_Shell" else 1, p["order"], p["title"].casefold()))
    for project in projects:
        page_dir = output / "projects" / project["slug"]
        page_dir.mkdir(parents=True, exist_ok=True)
        (page_dir / "index.html").write_text(project_page(project), encoding="utf-8")
    public_index = [{k: p[k] for k in ("repo", "title", "description", "category", "slug", "url", "cover", "branch", "github", "order")} for p in projects]
    for project in projects:
        for name, content in project["art_files"].items():
            target = output / "art" / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
    (output / "projects.json").write_text(json.dumps(public_index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    index_path = output / "index.html"
    index_path.write_text(inject_project_cards(index_path.read_text(encoding="utf-8"), projects), encoding="utf-8")
    (output / "sitemap.xml").write_text(build_sitemap(projects), encoding="utf-8")
    (output / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")
    shutil.rmtree(work, ignore_errors=True)
    (output / ".nojekyll").write_text("", encoding="utf-8")
    log(f"Build complete: {len(projects)} project pages generated.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        log(f"FATAL: {error}")
        raise
