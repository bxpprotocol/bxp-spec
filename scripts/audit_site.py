"""Audit the published site for the defects that quietly destroy credibility.

Checks every local href/src actually resolves to a file, flags pages missing
canonical/description/OG metadata, validates JSON-LD parses, and confirms the
sitemap only lists pages that exist.
"""

import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse
from xml.etree import ElementTree as ET

# Pass the site checkout as the first argument; defaults to a sibling directory.
_DEFAULT = Path(__file__).resolve().parents[2] / "bxpprotocol.github.io"
SITE = Path(sys.argv[1]) if len(sys.argv) > 1 else _DEFAULT
if not (SITE / "index.html").is_file():
    sys.exit(f"site not found at {SITE}: pass its path as the first argument")
problems = []


def rel(url: str) -> str | None:
    """Local path a href points at, or None if external/anchor/mailto."""
    u = urlparse(url)
    if u.scheme or u.netloc:
        return None
    if not u.path:
        return None
    # "/" is the site root, which is served by index.html.
    if u.path == "/":
        return "index.html"
    return u.path.lstrip("/")


print(f"auditing {SITE}\n")

pages = sorted(p for p in SITE.glob("*.html"))
print(f"{len(pages)} HTML pages\n")

# ── 1. link integrity ─────────────────────────────────────────────────────
all_files = {p.relative_to(SITE).as_posix() for p in SITE.rglob("*") if p.is_file()}
checked = 0

for page in pages:
    text = page.read_text(encoding="utf-8", errors="replace")
    for attr in ("href", "src"):
        for m in re.finditer(rf'{attr}="([^"]+)"', text):
            target = m.group(1)
            path = rel(target)
            if path is None:
                continue
            checked += 1
            if path not in all_files:
                problems.append(f"{page.name}: dead local link {attr}=\"{target}\"")

print(f"local links checked: {checked}")

# ── 2. required metadata ──────────────────────────────────────────────────
NEEDED = [
    ("canonical", r'<link[^>]+rel="canonical"'),
    ("description", r'<meta[^>]+name="description"'),
    ("og:title", r'<meta[^>]+property="og:title"'),
    ("og:url", r'<meta[^>]+property="og:url"'),
    ("title", r"<title>[^<]+</title>"),
    ("viewport", r'name="viewport"'),
]

for page in pages:
    text = page.read_text(encoding="utf-8", errors="replace")
    # A noindex page (an error page) is excluded from indexing, so Open Graph
    # metadata on it serves no purpose and an inbound link is not expected.
    noindex = "noindex" in text
    if 'http-equiv="refresh"' in text:
        continue  # redirect stubs for old URLs need no metadata
    missing = [
        name
        for name, pat in NEEDED
        if not re.search(pat, text)
        # Social previews are only worth having on pages that can be shared.
        and not (noindex and name.startswith("og:"))
    ]
    if missing:
        problems.append(f"{page.name}: missing {', '.join(missing)}")

# ── 3. JSON-LD parses ─────────────────────────────────────────────────────
total_ld = 0
for page in pages:
    text = page.read_text(encoding="utf-8", errors="replace")
    for i, block in enumerate(re.findall(
        r'<script type="application/ld\+json">(.*?)</script>', text, re.S
    )):
        total_ld += 1
        try:
            json.loads(block)
        except json.JSONDecodeError as e:
            snippet = block.strip()[:70].replace("\n", " ")
            problems.append(f"{page.name}: JSON-LD block {i} invalid — {e.msg} near {snippet!r}")

print(f"JSON-LD blocks validated: {total_ld}")

# ── 4. sitemap entries exist ──────────────────────────────────────────────
sm = SITE / "sitemap.xml"
if sm.exists():
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    root = ET.parse(sm).getroot()
    urls = [u.find("s:loc", ns).text for u in root.findall("s:url", ns)]
    for u in urls:
        path = rel(u)
        if path and path not in all_files:
            problems.append(f"sitemap.xml lists missing page: {u}")
    print(f"sitemap entries: {len(urls)}")

# ── 5. pages present but orphaned from the nav ────────────────────────────
nav_sources = ["index.html"] + [p.name for p in pages]
linked_from_index = set()
idx = (SITE / "index.html").read_text(encoding="utf-8", errors="replace")
for m in re.finditer(r'href="([^"#]+)"', idx):
    t = rel(m.group(1))
    if t:
        linked_from_index.add(t)

for page in pages:
    # index.html is the entry point, and 404.html is reached by a failed request
    # rather than by navigation, so neither needs an inbound link.
    if page.name in ("index.html", "404.html") or 'http-equiv="refresh"' in page.read_text(encoding="utf-8"):
        continue
    if page.name not in linked_from_index:
        problems.append(f"{page.name}: not linked from index.html (orphaned)")

# ── report ────────────────────────────────────────────────────────────────
print()
if problems:
    print(f"FAIL  {len(problems)} problem(s):\n")
    for p in problems:
        print("  -", p)
    sys.exit(1)

print("OK  no problems found")