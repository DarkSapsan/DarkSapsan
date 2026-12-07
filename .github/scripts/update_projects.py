#!/usr/bin/env python3
"""
Auto-syncs DarkSapsan's public GitHub repositories into themed SVG cards
and updates ONLY the <!-- PROJECTS:START --> ... <!-- PROJECTS:END --> block in README.md.
Private repositories are never queried or exposed.
"""

from __future__ import annotations

import html
import json
import os
import re
import textwrap
import urllib.error
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USERNAME", "DarkSapsan")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
MAX_PROJECTS = 4

ROOT = Path(__file__).resolve().parents[2]
ASSETS_DIR = ROOT / "assets"
README_PATH = ROOT / "README.md"

START_MARKER = "<!-- PROJECTS:START -->"
END_MARKER = "<!-- PROJECTS:END -->"


def fetch_public_repos(username: str) -> list[dict]:
    url = f"https://api.github.com/users/{username}/repos?type=owner&sort=updated&per_page=100"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{username}-profile-updater",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        print(f"[warn] Could not fetch repos from GitHub API: {exc}")
        return []

    public_repos = [
        r
        for r in data
        if not r.get("private", False)
        and not r.get("fork", False)
        and r.get("name", "").lower() != username.lower()
    ]
    public_repos.sort(
        key=lambda r: (r.get("stargazers_count", 0), r.get("pushed_at", "")),
        reverse=True,
    )
    return public_repos[:MAX_PROJECTS]


def detect_domain(name: str, desc: str, lang: str, topics: list[str]) -> str:
    blob = " ".join([name, desc, lang, *topics]).lower()
    if any(k in blob for k in ("sec", "audit", "pentest", "owasp", "vuln", "cyber", "ctf", "exploit", "scan", "auth")):
        return "security"
    if any(k in blob for k in ("ml", "ai", "data", "torch", "model", "nlp", "vision", "pandas", "jupyter", "predict", "analytics")):
        return "ml"
    if any(k in blob for k in ("web", "react", "next", "vue", "html", "css", "typescript", "javascript", "api", "fastapi", "django", "site")):
        return "web"
    return "ml" if lang.lower() == "python" else "web"


def header_art(domain: str) -> str:
    if domain == "security":
        return """
        <!-- Shield + Scan Art -->
        <g transform="translate(155, 22)">
          <path d="M60 4 L104 20 V52 C104 78 85 95 60 104 C35 95 16 78 16 52 V20 Z" fill="#181434" stroke="#a855f7" stroke-width="2"/>
          <path d="M60 14 L94 26 V50 C94 70 79 84 60 92 C41 84 26 70 26 50 V26 Z" fill="#0f172a" stroke="#38bdf8" stroke-opacity="0.7" stroke-width="1.3"/>
          <rect x="46" y="48" width="28" height="22" rx="4" fill="#1e1b4b" stroke="#c084fc" stroke-width="1.5"/>
          <path d="M52 48 V41 C52 35 68 35 68 41 V48" fill="none" stroke="#38bdf8" stroke-width="2"/>
          <circle cx="60" cy="58" r="2.8" fill="#38bdf8"/>
          <line x1="60" y1="60" x2="60" y2="65" stroke="#38bdf8" stroke-width="1.8" stroke-linecap="round"/>
        </g>
        """
    if domain == "ml":
        return """
        <!-- Neural Network + Analytics Art -->
        <g transform="translate(128, 22)">
          <rect x="0" y="6" width="174" height="92" rx="8" fill="#111428" stroke="#8b5cf6" stroke-opacity="0.7" stroke-width="1.5"/>
          <g stroke="#a855f7" stroke-opacity="0.5" stroke-width="1.2">
            <line x1="28" y1="30" x2="66" y2="22"/>
            <line x1="28" y1="30" x2="66" y2="52"/>
            <line x1="28" y1="54" x2="66" y2="22"/>
            <line x1="28" y1="54" x2="66" y2="52"/>
            <line x1="28" y1="54" x2="66" y2="80"/>
            <line x1="28" y1="76" x2="66" y2="52"/>
            <line x1="28" y1="76" x2="66" y2="80"/>
            <line x1="66" y1="22" x2="104" y2="38"/>
            <line x1="66" y1="52" x2="104" y2="38"/>
            <line x1="66" y1="52" x2="104" y2="68"/>
            <line x1="66" y1="80" x2="104" y2="68"/>
          </g>
          <circle cx="28" cy="30" r="4" fill="#38bdf8"/>
          <circle cx="28" cy="54" r="4" fill="#38bdf8"/>
          <circle cx="28" cy="76" r="4" fill="#38bdf8"/>
          <circle cx="66" cy="22" r="4.2" fill="#c084fc"/>
          <circle cx="66" cy="52" r="4.5" fill="#a855f7"/>
          <circle cx="66" cy="80" r="4.2" fill="#c084fc"/>
          <circle cx="104" cy="38" r="4.5" fill="#10b981"/>
          <circle cx="104" cy="68" r="4.2" fill="#38bdf8"/>
          <rect x="124" y="56" width="9" height="28" rx="2" fill="#6366f1"/>
          <rect x="138" y="42" width="9" height="42" rx="2" fill="#8b5cf6"/>
          <rect x="152" y="26" width="9" height="58" rx="2" fill="#38bdf8"/>
        </g>
        """
    return """
    <!-- Web App Window Art -->
    <g transform="translate(128, 22)">
      <rect x="0" y="6" width="174" height="92" rx="8" fill="#111428" stroke="#38bdf8" stroke-opacity="0.7" stroke-width="1.5"/>
      <rect x="1" y="7" width="172" height="18" rx="7" fill="#1b1838"/>
      <circle cx="13" cy="16" r="2.8" fill="#f43f5e"/>
      <circle cx="23" cy="16" r="2.8" fill="#f59e0b"/>
      <circle cx="33" cy="16" r="2.8" fill="#10b981"/>
      <rect x="48" y="12" width="84" height="8" rx="4" fill="#0d1117"/>
      <rect x="14" y="34" width="64" height="52" rx="5" fill="#1a1736" stroke="#a855f7" stroke-opacity="0.5"/>
      <rect x="22" y="42" width="48" height="7" rx="2" fill="#a855f7" fill-opacity="0.7"/>
      <rect x="22" y="54" width="38" height="5" rx="2" fill="#64748b"/>
      <rect x="22" y="64" width="44" height="5" rx="2" fill="#475569"/>
      <rect x="22" y="74" width="28" height="6" rx="3" fill="#38bdf8"/>
      <rect x="88" y="34" width="72" height="22" rx="5" fill="#131c33" stroke="#38bdf8" stroke-opacity="0.5"/>
      <rect x="88" y="64" width="72" height="22" rx="5" fill="#1a1736" stroke="#8b5cf6" stroke-opacity="0.5"/>
      <path d="M98 48 L112 40 L126 46 L146 39" stroke="#38bdf8" stroke-width="1.8" fill="none"/>
      <path d="M98 76 H148" stroke="#c084fc" stroke-width="2" stroke-linecap="round"/>
    </g>
    """


def render_project_card_svg(
    badge: str,
    title: str,
    subtitle: str,
    description: str,
    tags: list[str],
    cta_text: str,
    stats_text: str,
    domain: str,
) -> str:
    wrapped = textwrap.wrap(description.strip(), width=48)[:2]
    if not wrapped:
        wrapped = ["Production engineering project built by DarkSapsan."]
    if len(wrapped) == 2 and len(description.strip()) > len(" ".join(wrapped)) + 3:
        wrapped[1] = wrapped[1].rstrip(" .") + "..."

    desc_line1 = html.escape(wrapped[0])
    desc_line2 = html.escape(wrapped[1]) if len(wrapped) > 1 else ""

    tag_elements = []
    cur_x = 22
    for tag in tags[:4]:
        clean = tag.upper()[:14]
        w = max(46, len(clean) * 7 + 18)
        if cur_x + w > 408:
            break
        tag_elements.append(
            f'<rect x="{cur_x}" y="226" width="{w}" height="22" rx="5" '
            f'fill="#16142e" stroke="#4c1d95" stroke-opacity="0.9"/>'
            f'<text x="{cur_x + w / 2:.1f}" y="240.5" text-anchor="middle" '
            f'class="mono" font-size="9.5" fill="#c4b5fd">{html.escape(clean)}</text>'
        )
        cur_x += w + 8

    art = header_art(domain)
    return f"""<svg width="430" height="312" viewBox="0 0 430 312" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="cardBg" x1="0" y1="0" x2="430" y2="312" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0e111d"/>
      <stop offset="100%" stop-color="#151229"/>
    </linearGradient>
    <linearGradient id="topSky" x1="0" y1="0" x2="0" y2="132" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#14112e"/>
      <stop offset="100%" stop-color="#221544"/>
    </linearGradient>
    <linearGradient id="ctaGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#8b5cf6"/>
      <stop offset="100%" stop-color="#38bdf8"/>
    </linearGradient>
    <linearGradient id="borderG" x1="0" y1="0" x2="430" y2="312" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#a855f7" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0.45"/>
    </linearGradient>
    <clipPath id="cClip">
      <rect x="1" y="1" width="428" height="310" rx="14"/>
    </clipPath>
  </defs>
  <style>
    .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }}
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
  </style>

  <g clip-path="url(#cClip)">
    <rect width="430" height="312" fill="url(#cardBg)"/>

    <!-- Top Illustration Panel -->
    <rect x="0" y="0" width="430" height="132" fill="url(#topSky)"/>
    <!-- Subtle stars & skyline -->
    <circle cx="38" cy="24" r="1.2" fill="#e9d5ff" fill-opacity="0.7"/>
    <circle cx="96" cy="40" r="1" fill="#38bdf8" fill-opacity="0.7"/>
    <circle cx="348" cy="28" r="1.3" fill="#c084fc" fill-opacity="0.7"/>
    <circle cx="394" cy="48" r="1.1" fill="#38bdf8" fill-opacity="0.7"/>
    <circle cx="384" cy="32" r="12" fill="#e9d5ff" fill-opacity="0.16"/>
    <circle cx="384" cy="32" r="7" fill="#e9d5ff" fill-opacity="0.82"/>
    <circle cx="387" cy="30" r="6" fill="#181236"/>
    <path d="M0 132 V112 H24 V102 H48 V116 H82 V96 H108 V114 H326 V100 H354 V112 H384 V94 H410 V110 H430 V132 Z" fill="#100d22"/>

    <!-- Badge -->
    <rect x="16" y="14" width="96" height="21" rx="5" fill="#0d1117" fill-opacity="0.82" stroke="#a855f7" stroke-opacity="0.55"/>
    <text x="64" y="28" text-anchor="middle" class="mono" font-size="9.5" font-weight="600" fill="#d8b4fe">{html.escape(badge)}</text>

    {art}

    <line x1="0" y1="132" x2="430" y2="132" stroke="#a855f7" stroke-opacity="0.28"/>

    <!-- Card Body -->
    <text x="22" y="158" class="sans" font-size="17" font-weight="700" fill="#f8fafc">{html.escape(title[:32])}</text>
    <text x="22" y="176" class="mono" font-size="10" font-weight="600" letter-spacing="1.2" fill="#38bdf8">{html.escape(subtitle[:46])}</text>

    <text x="22" y="198" class="sans" font-size="12" fill="#cbd5e1">{desc_line1}</text>
    <text x="22" y="214" class="sans" font-size="12" fill="#cbd5e1">{desc_line2}</text>

    <!-- Tags -->
    {"".join(tag_elements)}

    <!-- CTA Pill & Stats -->
    <rect x="22" y="264" width="166" height="30" rx="15" fill="url(#ctaGrad)"/>
    <text x="105" y="283" text-anchor="middle" class="sans" font-size="11.5" font-weight="700" fill="#0b0e18">{html.escape(cta_text)}</text>

    <text x="408" y="283" text-anchor="end" class="mono" font-size="11" fill="#94a3b8">{html.escape(stats_text)}</text>
  </g>

  <rect x="1" y="1" width="428" height="310" rx="14" stroke="url(#borderG)" stroke-width="1.4"/>
</svg>
"""


def build_stealth_cards() -> tuple[list[dict], str]:
    items = [
        {
            "file": "assets/project-1.svg",
            "badge": "R&D / 01",
            "title": "ML & Data Analytics Systems",
            "subtitle": "PYTHON  ·  ML PIPELINES & ANALYTICS",
            "description": "End-to-end machine learning workflows, predictive modeling, and data analytics pipelines currently developed in private.",
            "tags": ["Python", "PyTorch", "Pandas", "SQL"],
            "cta": "In Private Dev",
            "stats": "Public Soon",
            "domain": "ml",
            "url": f"https://github.com/{USERNAME}?tab=repositories",
            "details_title": "ML & Data Analytics — Core Focus & Upcoming Releases",
            "details_body": (
                "- Data ingestion, cleaning, feature engineering, and exploratory analytics in Python\n"
                "- Classical ML & Deep Learning models (Scikit-learn, PyTorch) built for real-world datasets\n"
                "- Automated dashboards, anomaly detection, and reproducible evaluation pipelines\n"
                "- *Public open-source repositories will automatically appear in this grid once published.*"
            ),
        },
        {
            "file": "assets/project-2.svg",
            "badge": "R&D / 02",
            "title": "Web Apps & Security Auditing",
            "subtitle": "FULL-STACK WEB  ·  APPSEC & PENTEST",
            "description": "Modern web platforms engineered from the ground up with full-scope security auditing, hardening, and threat modeling.",
            "tags": ["FastAPI", "React", "OWASP", "AppSec"],
            "cta": "In Private Dev",
            "stats": "Public Soon",
            "domain": "security",
            "url": f"https://github.com/{USERNAME}?tab=repositories",
            "details_title": "Web Engineering & Security Audit — Core Focus",
            "details_body": (
                "- Full-stack web applications and REST/WebSocket APIs (Python, TypeScript, React/Next.js)\n"
                "- Comprehensive security audits: OWASP Top 10, authentication/authorization review, API & infra hardening\n"
                "- Automated recon, vulnerability assessment scripts, and security verification workflows\n"
                "- *Active client and R&D repositories remain private; public releases sync here automatically.*"
            ),
        },
    ]

    for item in items:
        svg = render_project_card_svg(
            badge=item["badge"],
            title=item["title"],
            subtitle=item["subtitle"],
            description=item["description"],
            tags=item["tags"],
            cta_text=item["cta"],
            stats_text=item["stats"],
            domain=item["domain"],
        )
        (ROOT / item["file"]).write_text(svg, encoding="utf-8")

    return items, (
        "<sub>Active R&amp;D repositories are currently kept private — any repository switched to public "
        "will automatically appear as an interactive card above via GitHub Actions.</sub>"
    )


def build_public_cards(repos: list[dict]) -> tuple[list[dict], str]:
    items = []
    for idx, repo in enumerate(repos, start=1):
        name = repo["name"]
        lang = repo.get("language") or "Code"
        desc = repo.get("description") or f"Public {lang} repository by {USERNAME}."
        topics = repo.get("topics") or []
        stars = repo.get("stargazers_count", 0)
        forks = repo.get("forks_count", 0)
        url = repo["html_url"]
        domain = detect_domain(name, desc, lang, topics)

        tags = [lang] + [t for t in topics if t.lower() != lang.lower()][:3]
        if len(tags) < 2:
            tags.append("Open Source")

        file_rel = f"assets/project-{idx}.svg"
        svg = render_project_card_svg(
            badge=f"PROJECT / {idx:02d}",
            title=name,
            subtitle=f"{lang.upper()}  ·  PUBLIC REPOSITORY",
            description=desc,
            tags=tags,
            cta_text="View repository ↗",
            stats_text=f"★ {stars}   ⑂ {forks}",
            domain=domain,
        )
        (ROOT / file_rel).write_text(svg, encoding="utf-8")

        topic_line = ", ".join(f"`{t}`" for t in topics) if topics else f"`{lang}`"
        items.append(
            {
                "file": file_rel,
                "title": name,
                "url": url,
                "details_title": f"{name} — Tech stack & repository overview",
                "details_body": (
                    f"- **Description:** {desc}\n"
                    f"- **Primary Language:** `{lang}` · **Stars:** `{stars}` · **Forks:** `{forks}`\n"
                    f"- **Topics:** {topic_line}\n"
                    f"- **Repository:** [{url}]({url})"
                ),
            }
        )

    return items, "<sub>Auto-synced daily from public repositories via GitHub Actions.</sub>"


def render_markdown_block(items: list[dict], footnote: str) -> str:
    rows = []
    for i in range(0, len(items), 2):
        pair = items[i : i + 2]
        cells = []
        for item in pair:
            cells.append(
                f'    <td width="50%" align="center">\n'
                f'      <a href="{item["url"]}">\n'
                f'        <img src="{item["file"]}" alt="{html.escape(item["title"])}" width="100%" />\n'
                f'      </a>\n'
                f'    </td>'
            )
        if len(cells) == 1:
            cells.append('    <td width="50%"></td>')
        rows.append("  <tr>\n" + "\n".join(cells) + "\n  </tr>")

    table_html = "<table>\n" + "\n".join(rows) + "\n</table>"

    details_blocks = []
    for item in items:
        details_blocks.append(
            f"<details>\n"
            f"<summary><strong>✦ {html.escape(item['details_title'])}</strong></summary>\n\n"
            f"{item['details_body']}\n\n"
            f"</details>"
        )

    return "\n\n".join([table_html, "\n\n".join(details_blocks), footnote])


def cleanup_old_cards() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for old in ASSETS_DIR.glob("project-*.svg"):
        old.unlink()


def update_readme(section_md: str) -> None:
    content = README_PATH.read_text(encoding="utf-8")
    pattern = re.compile(
        rf"{re.escape(START_MARKER)}.*?{re.escape(END_MARKER)}",
        flags=re.DOTALL,
    )
    replacement = f"{START_MARKER}\n{section_md}\n{END_MARKER}"
    if not pattern.search(content):
        raise RuntimeError(f"Markers {START_MARKER} / {END_MARKER} not found in README.md")
    new_content = pattern.sub(replacement, content, count=1)
    README_PATH.write_text(new_content, encoding="utf-8")


def main() -> None:
    cleanup_old_cards()
    repos = fetch_public_repos(USERNAME)
    if repos:
        print(f"[info] Found {len(repos)} public repo(s): {[r['name'] for r in repos]}")
        items, footnote = build_public_cards(repos)
    else:
        print("[info] 0 public repos found (excluding profile repo). Rendering stealth R&D cards.")
        items, footnote = build_stealth_cards()

    section_md = render_markdown_block(items, footnote)
    update_readme(section_md)
    print("[ok] Updated SVG project cards and README.md successfully.")


if __name__ == "__main__":
    main()
