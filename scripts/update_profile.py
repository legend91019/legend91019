#!/usr/bin/env python3
"""
Self-hosted GitHub Profile Dashboard Generator for legend91019.

Zero third-party dependencies (Python 3.10+ stdlib only).
Fetches live GraphQL telemetry via GITHUB_TOKEN (in GitHub Actions) or `gh api graphql` (locally),
renders dual-theme (dark/light) SVG cards into ./assets/, and updates auto-synced blocks in README.md.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import re
import subprocess
import urllib.request
from collections import defaultdict
from pathlib import Path

USERNAME = "legend91019"
REPO_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = REPO_ROOT / "assets"
README_PATH = REPO_ROOT / "README.md"

# Exclude non-dev / proxy utility repos when syncing public Star Lists
STAR_EXCLUDE_PATTERNS = {
    "diningfactory/panda-vpn-pro",
    "2dust/v2rayng",
    "legend91019/legend91019",
}

STAR_LIST_META = {
    "Learning": ("📚 大模型与 Agent 核心学习资料 (Learning)", 12),
    "Tools": ("🛠️ 科研工作流与智能体开源工具 (Research & Agent Tools)", 12),
    "Open_Resource": ("🌐 关注与参与的开源智能体生态 (Agent Ecosystem)", 8),
    "School_Time": ("🎓 厦大课程资料与校园工程实践 (XMU & Campus Projects)", 10),
}

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    name
    login
    followers { totalCount }
    starredRepositories { totalCount }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalPullRequestReviewContributions
      totalIssueContributions
      totalRepositoryContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
            date
            weekday
          }
        }
      }
    }
    repositories(
      first: 100
      ownerAffiliations: OWNER
      isFork: false
      privacy: PUBLIC
      orderBy: {field: UPDATED_AT, direction: DESC}
    ) {
      totalCount
      nodes {
        name
        description
        stargazerCount
        forkCount
        updatedAt
        primaryLanguage { name color }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name color }
          }
        }
      }
    }
    pullRequests(first: 100, orderBy: {field: CREATED_AT, direction: DESC}) {
      totalCount
      nodes {
        number
        title
        state
        url
        createdAt
        mergedAt
        additions
        deletions
        repository {
          nameWithOwner
          stargazerCount
          isPrivate
          owner { login }
        }
      }
    }
    lists(first: 15) {
      totalCount
      nodes {
        name
        description
        items(first: 40) {
          totalCount
          nodes {
            ... on Repository {
              nameWithOwner
              description
              stargazerCount
              url
              primaryLanguage { name }
            }
          }
        }
      }
    }
  }
}
"""

THEMES = {
    "dark": {
        "bg": "#0d1117",
        "bg_grad_start": "#0f172a",
        "bg_grad_end": "#0d1117",
        "card_bg": "#161b22",
        "border": "#30363d",
        "grid": "#21262d",
        "text_primary": "#f0f6fc",
        "text_secondary": "#8b949e",
        "text_muted": "#6e7681",
        "accent": "#58a6ff",
        "accent_2": "#a371f7",
        "accent_3": "#3fb950",
        "pill_bg": "#1f2937",
        "pill_border": "#374151",
        "pill_text": "#93c5fd",
        "bar_track": "#21262d",
        "heat_0": "#161b22",
        "heat_1": "#0e4429",
        "heat_2": "#006d32",
        "heat_3": "#26a641",
        "heat_4": "#39d353",
        "snake_head": "#58a6ff",
        "snake_glow": "#a371f7",
    },
    "light": {
        "bg": "#ffffff",
        "bg_grad_start": "#f8fafc",
        "bg_grad_end": "#ffffff",
        "card_bg": "#f6f8fa",
        "border": "#d0d7de",
        "grid": "#eaeef2",
        "text_primary": "#1f2328",
        "text_secondary": "#59636e",
        "text_muted": "#8c959f",
        "accent": "#0969da",
        "accent_2": "#8250df",
        "accent_3": "#1a7f37",
        "pill_bg": "#eff6ff",
        "pill_border": "#bfdbfe",
        "pill_text": "#1d4ed8",
        "bar_track": "#eaeef2",
        "heat_0": "#ebedf0",
        "heat_1": "#9be9a8",
        "heat_2": "#40c463",
        "heat_3": "#30a14e",
        "heat_4": "#216e39",
        "snake_head": "#0969da",
        "snake_glow": "#8250df",
    },
}

FALLBACK_LANG_COLORS = {
    "Python": "#3572A5",
    "TypeScript": "#3178c6",
    "JavaScript": "#f1e05a",
    "C++": "#f34b7d",
    "C#": "#178600",
    "Astro": "#ff5a03",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "Shell": "#89e051",
}


def fetch_github_data(login: str) -> dict:
    token = os.environ.get("GH_PAT") or os.environ.get("GITHUB_TOKEN")
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": login}}).encode("utf-8")

    if token:
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": f"{login}-profile-dashboard",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
    else:
        proc = subprocess.run(
            ["gh", "api", "graphql", "-f", f"login={login}", "-f", f"query={GRAPHQL_QUERY}"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        raw = json.loads(proc.stdout)

    if "errors" in raw and not raw.get("data"):
        raise RuntimeError(f"GraphQL query failed: {raw['errors']}")
    return raw["data"]["user"]


def compute_metrics(user: dict) -> dict:
    repos = user["repositories"]["nodes"]
    total_stars_earned = sum(r["stargazerCount"] for r in repos)
    original_repo_count = user["repositories"]["totalCount"]

    # Aggregate language bytes across non-fork public repositories
    lang_bytes: dict[str, int] = defaultdict(int)
    lang_colors: dict[str, str] = {}
    for r in repos:
        # Skip profile repo itself
        if r["name"].lower() == USERNAME.lower():
            continue
        for edge in (r.get("languages") or {}).get("edges", []):
            lname = edge["node"]["name"]
            lcolor = edge["node"].get("color") or FALLBACK_LANG_COLORS.get(lname, "#58a6ff")
            lang_bytes[lname] += int(edge["size"])
            lang_colors[lname] = lcolor

    sorted_langs = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)
    total_bytes = sum(v for _, v in sorted_langs) or 1
    top_langs = []
    for name, size in sorted_langs[:6]:
        pct = size / total_bytes * 100.0
        top_langs.append({"name": name, "size": size, "pct": pct, "color": lang_colors[name]})

    if len(sorted_langs) > 6:
        other_size = sum(v for _, v in sorted_langs[6:])
        if other_size / total_bytes * 100.0 >= 0.5:
            top_langs.append({
                "name": "Other",
                "size": other_size,
                "pct": other_size / total_bytes * 100.0,
                "color": "#8b949e",
            })

    # External PRs analysis
    pr_nodes = user["pullRequests"]["nodes"]
    total_prs = user["pullRequests"]["totalCount"]
    ext_by_repo: dict[str, dict] = {}
    ext_merged_total = 0
    ext_open_total = 0
    ext_merged_additions = 0
    ext_merged_deletions = 0

    for pr in pr_nodes:
        repo = pr["repository"]
        if repo["isPrivate"] or repo["owner"]["login"].lower() == USERNAME.lower():
            continue
        rname = repo["nameWithOwner"]
        state = pr["state"]
        add = int(pr.get("additions") or 0)
        dele = int(pr.get("deletions") or 0)
        if state == "MERGED":
            ext_merged_total += 1
            ext_merged_additions += add
            ext_merged_deletions += dele
        elif state == "OPEN":
            ext_open_total += 1

        if state in ("MERGED", "OPEN"):
            entry = ext_by_repo.setdefault(
                rname,
                {
                    "repo": rname,
                    "stars": repo["stargazerCount"],
                    "merged": [],
                    "open": [],
                    "merged_add": 0,
                    "merged_del": 0,
                },
            )
            item = {
                "number": pr["number"],
                "title": pr["title"].strip(),
                "url": pr["url"],
                "state": state,
                "additions": add,
                "deletions": dele,
            }
            if state == "MERGED":
                entry["merged"].append(item)
                entry["merged_add"] += add
                entry["merged_del"] += dele
            else:
                entry["open"].append(item)

    def repo_sort_key(item: dict) -> tuple:
        has_engineering_pr = 1 if item["repo"] != "open-goat/pequalnp-proofs" else 0
        has_merged = 1 if len(item["merged"]) > 0 else 0
        return (has_merged, has_engineering_pr, item["stars"], len(item["merged"]) + len(item["open"]))

    ext_repos_sorted = sorted(ext_by_repo.values(), key=repo_sort_key, reverse=True)

    cc = user["contributionsCollection"]
    return {
        "commits_1y": cc["totalCommitContributions"],
        "prs_1y": cc["totalPullRequestContributions"],
        "total_prs": total_prs,
        "ext_merged": ext_merged_total,
        "ext_open": ext_open_total,
        "ext_merged_add": ext_merged_additions,
        "ext_merged_del": ext_merged_deletions,
        "ext_by_repo": ext_by_repo,
        "ext_repos_count": len(ext_repos_sorted),
        "ext_repos": ext_repos_sorted,
        "original_repos": original_repo_count,
        "stars_earned": total_stars_earned,
        "starred_count": user["starredRepositories"]["totalCount"],
        "total_contribs_1y": cc["contributionCalendar"]["totalContributions"],
        "calendar_weeks": cc["contributionCalendar"]["weeks"],
        "top_langs": top_langs,
        "lists": user["lists"]["nodes"],
    }


def fmt_num(n: int) -> str:
    if n >= 1000:
        return f"{n / 1000:.1f}k"
    return str(n)


def render_banner_svg(metrics: dict, theme_name: str) -> str:
    t = THEMES[theme_name]
    tags = [
        ("Fine-Tuning & Continual LoRA", 208),
        ("Agent Memory & Harness", 168),
        ("Multi-Agent Systems", 146),
    ]
    tag_x = 40
    tag_elems = []
    for tag, w in tags:
        tag_elems.append(
            f'<g transform="translate({tag_x}, 138)">'
            f'<rect width="{w}" height="26" rx="13" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="1"/>'
            f'<text x="{w / 2:.1f}" y="17" text-anchor="middle" fill="{t["pill_text"]}" '
            f'font-size="11.2" font-weight="600" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">'
            f'{html.escape(tag)}</text></g>'
        )
        tag_x += w + 8

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="192" viewBox="0 0 860 192" fill="none">
  <defs>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="860" y2="192" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['bg_grad_start']}"/>
      <stop offset="100%" stop-color="{t['bg_grad_end']}"/>
    </linearGradient>
    <linearGradient id="accentGrad" x1="0" y1="0" x2="860" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['accent']}"/>
      <stop offset="55%" stop-color="{t['accent_2']}"/>
      <stop offset="100%" stop-color="{t['accent_3']}"/>
    </linearGradient>
    <pattern id="dotGrid" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1" fill="{t['grid']}" opacity="0.85"/>
    </pattern>
  </defs>

  <rect x="0.5" y="0.5" width="859" height="191" rx="14" fill="url(#bgGrad)" stroke="{t['border']}"/>
  <rect x="1" y="1" width="858" height="190" rx="14" fill="url(#dotGrid)" opacity="0.7"/>
  <rect x="1" y="1" width="858" height="4" rx="2" fill="url(#accentGrad)"/>

  <!-- Right terminal telemetry card (x=608..828) -->
  <g transform="translate(608, 32)">
    <rect width="220" height="128" rx="10" fill="{t['card_bg']}" stroke="{t['border']}"/>
    <circle cx="16" cy="15" r="4" fill="#ff5f56"/>
    <circle cx="30" cy="15" r="4" fill="#ffbd2e"/>
    <circle cx="44" cy="15" r="4" fill="#27c93f"/>
    <text x="60" y="18.5" fill="{t['text_muted']}" font-size="10.5" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">legend91019@xmu-ai:~</text>
    <line x1="0" y1="28" x2="220" y2="28" stroke="{t['border']}"/>

    <text x="14" y="49" fill="{t['text_secondary']}" font-size="11" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">
      <tspan fill="{t['accent_3']}">▸</tspan> Papers: <tspan fill="{t['text_primary']}" font-weight="600">2 Continual LoRA</tspan>
    </text>
    <text x="14" y="70" fill="{t['text_secondary']}" font-size="11" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">
      <tspan fill="{t['accent']}">▸</tspan> Project: <tspan fill="{t['text_primary']}" font-weight="600">ResearchFlow</tspan>
    </text>
    <text x="14" y="91" fill="{t['text_secondary']}" font-size="11" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">
      <tspan fill="{t['accent_2']}">▸</tspan> OSS Merged: <tspan fill="{t['text_primary']}" font-weight="600">{metrics['ext_merged']} PRs (+{fmt_num(metrics['ext_merged_add'])})</tspan>
    </text>
    <text x="14" y="112" fill="{t['text_secondary']}" font-size="11" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">
      <tspan fill="{t['accent_3']}">▸</tspan> Commits (1Y): <tspan fill="{t['text_primary']}" font-weight="600">{metrics['commits_1y']}</tspan>
    </text>
  </g>

  <!-- Primary Identity (x=40..580) -->
  <text x="40" y="54" fill="{t['text_primary']}" font-size="26" font-weight="700" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif">
    王勇顺 <tspan fill="{t['text_secondary']}" font-size="19" font-weight="500">· Yongshun Wang</tspan>
  </text>

  <text x="40" y="83" fill="{t['accent']}" font-size="14" font-weight="600" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif">
    厦门大学人工智能系 · Dept. of AI, Xiamen University
  </text>

  <text x="40" y="111" fill="{t['text_secondary']}" font-size="13" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif">
    Build from fundamentals · Measure with experiments · Share what works
  </text>

  {''.join(tag_elems)}
</svg>
"""


def render_stats_svg(metrics: dict, theme_name: str) -> str:
    t = THEMES[theme_name]
    rows = [
        ("Annual Commits (1Y)", str(metrics["commits_1y"]), t["accent"]),
        ("Pull Requests (Total / Merged Ext)", f"{metrics['total_prs']} / {metrics['ext_merged']} Merged", t["accent_2"]),
        ("Merged Upstream Code Diff", f"+{metrics['ext_merged_add']:,} / -{metrics['ext_merged_del']:,}", t["accent_3"]),
        ("Original Public Repositories", str(metrics["original_repos"]), t["accent"]),
        ("Stars Earned / Curated Stars", f"★ {metrics['stars_earned']}  ·  ☆ {metrics['starred_count']} Saved", t["accent_2"]),
    ]

    row_svg = []
    y = 66
    for label, val, dot_color in rows:
        row_svg.append(
            f'<circle cx="28" cy="{y - 4}" r="4" fill="{dot_color}"/>'
            f'<text x="42" y="{y}" fill="{t["text_secondary"]}" font-size="12.5" '
            f'font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', sans-serif">{html.escape(label)}</text>'
            f'<text x="394" y="{y}" text-anchor="end" fill="{t["text_primary"]}" font-size="13" font-weight="700" '
            f'font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">{html.escape(val)}</text>'
        )
        y += 28

    today_str = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d UTC")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="420" height="218" viewBox="0 0 420 218" fill="none">
  <rect x="0.5" y="0.5" width="419" height="217" rx="12" fill="{t['bg']}" stroke="{t['border']}"/>
  <text x="24" y="34" fill="{t['text_primary']}" font-size="15" font-weight="700" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', sans-serif">
    📊 GitHub &amp; Open-Source Telemetry
  </text>
  <line x1="24" y1="46" x2="396" y2="46" stroke="{t['grid']}"/>
  {''.join(row_svg)}
  <text x="24" y="203" fill="{t['text_muted']}" font-size="10.5" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">
    Self-hosted SVG · Auto-synced via GitHub Actions ({today_str})
  </text>
</svg>
"""


def render_langs_svg(metrics: dict, theme_name: str) -> str:
    t = THEMES[theme_name]
    langs = metrics["top_langs"]
    bar_x = 24
    bar_w = 372
    bar_y = 58

    segments = []
    cur_x = float(bar_x)
    for lang in langs:
        seg_w = max(3.0, bar_w * (lang["pct"] / 100.0))
        if cur_x + seg_w > bar_x + bar_w:
            seg_w = (bar_x + bar_w) - cur_x
        if seg_w > 0:
            segments.append(
                f'<rect x="{cur_x:.2f}" y="{bar_y}" width="{seg_w:.2f}" height="12" fill="{lang["color"]}"/>'
            )
            cur_x += seg_w

    legend_items = []
    for idx, lang in enumerate(langs[:6]):
        col = idx % 2
        row = idx // 2
        lx = 26 + col * 188
        ly = 100 + row * 32
        legend_items.append(
            f'<circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{lang["color"]}"/>'
            f'<text x="{lx + 17}" y="{ly}" fill="{t["text_primary"]}" font-size="12.5" font-weight="600" '
            f'font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', sans-serif">{html.escape(lang["name"])}</text>'
            f'<text x="{lx + 168}" y="{ly}" text-anchor="end" fill="{t["text_secondary"]}" font-size="12" '
            f'font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">{lang["pct"]:.1f}%</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="420" height="218" viewBox="0 0 420 218" fill="none">
  <defs>
    <clipPath id="barClip">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="12" rx="6"/>
    </clipPath>
  </defs>
  <rect x="0.5" y="0.5" width="419" height="217" rx="12" fill="{t['bg']}" stroke="{t['border']}"/>
  <text x="24" y="34" fill="{t['text_primary']}" font-size="15" font-weight="700" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', sans-serif">
    🧠 Original Codebase Languages
  </text>
  <text x="396" y="34" text-anchor="end" fill="{t['text_muted']}" font-size="11" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">
    Non-Fork Repos
  </text>
  <line x1="24" y1="46" x2="396" y2="46" stroke="{t['grid']}"/>

  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="12" rx="6" fill="{t['bar_track']}"/>
  <g clip-path="url(#barClip)">
    {''.join(segments)}
  </g>

  {''.join(legend_items)}

  <text x="24" y="203" fill="{t['text_muted']}" font-size="10.5" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">
    Computed from original public repositories (excludes forks)
  </text>
</svg>
"""


def render_contrib_snake_svg(metrics: dict, theme_name: str) -> str:
    """
    Renders a dual-theme 53-week GitHub contribution grid with an animated snake trail
    across real active contribution days (serves as zero-broken-link initial SVG and local preview;
    Platane/snk@v3 updates this file on GitHub Actions).
    """
    t = THEMES[theme_name]
    weeks = metrics["calendar_weeks"][-53:]
    cell = 11
    gap = 3
    step = cell + gap
    ox = 54
    oy = 46

    max_c = max(
        (d["contributionCount"] for w in weeks for d in w["contributionDays"]),
        default=1,
    ) or 1

    rects = []
    active_points: list[tuple[float, float, int]] = []

    for wi, week in enumerate(weeks):
        for day in week["contributionDays"]:
            di = int(day["weekday"])
            cnt = int(day["contributionCount"])
            x = ox + wi * step
            y = oy + di * step
            if cnt == 0:
                fill = t["heat_0"]
            else:
                ratio = cnt / max_c
                if ratio <= 0.25:
                    fill = t["heat_1"]
                elif ratio <= 0.50:
                    fill = t["heat_2"]
                elif ratio <= 0.75:
                    fill = t["heat_3"]
                else:
                    fill = t["heat_4"]
                active_points.append((x + cell / 2.0, y + cell / 2.0, cnt))
            rects.append(
                f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{fill}"/>'
            )

    # Build a smooth Manhattan path visiting active contribution clusters across the year
    sampled = active_points[:: max(1, len(active_points) // 28)] if active_points else [(ox + 5.5, oy + 5.5, 1)]
    if active_points and sampled[-1] != active_points[-1]:
        sampled.append(active_points[-1])

    path_cmds = [f"M {sampled[0][0]:.1f} {sampled[0][1]:.1f}"]
    path_len = 0.0
    prev_x, prev_y = sampled[0][0], sampled[0][1]
    for px, py, _ in sampled[1:]:
        # Orthogonal L-bend so the snake moves along the grid cells neatly
        path_cmds.append(f"L {px:.1f} {prev_y:.1f}")
        path_cmds.append(f"L {px:.1f} {py:.1f}")
        path_len += abs(px - prev_x) + abs(py - prev_y)
        prev_x, prev_y = px, py
    path_d = " ".join(path_cmds)
    snake_body_len = max(90, min(220, int(path_len * 0.18)))
    total_cycle = max(400, int(path_len + snake_body_len))

    day_labels = [
        f'<text x="22" y="{oy + 1 * step + 9}" fill="{t["text_muted"]}" font-size="10" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">Mon</text>',
        f'<text x="22" y="{oy + 3 * step + 9}" fill="{t["text_muted"]}" font-size="10" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">Wed</text>',
        f'<text x="22" y="{oy + 5 * step + 9}" fill="{t["text_muted"]}" font-size="10" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">Fri</text>',
    ]

    legend_x = 690
    legend_y = 158
    legend_cells = "".join(
        f'<rect x="{legend_x + i * 14}" y="{legend_y}" width="10" height="10" rx="2" fill="{t[f"heat_{i}"]}"/>'
        for i in range(5)
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="182" viewBox="0 0 860 182" fill="none">
  <style>
    @keyframes snakeCrawl {{
      0% {{ stroke-dashoffset: {snake_body_len}; }}
      100% {{ stroke-dashoffset: -{int(path_len)}; }}
    }}
    .snake-trail {{
      stroke-dasharray: {snake_body_len} {total_cycle};
      animation: snakeCrawl 14s linear infinite;
    }}
  </style>
  <rect x="0.5" y="0.5" width="859" height="181" rx="12" fill="{t['bg']}" stroke="{t['border']}"/>
  <text x="24" y="28" fill="{t['text_primary']}" font-size="13.5" font-weight="700" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', sans-serif">
    🐍 Annual Contribution Activity · {metrics['total_contribs_1y']} Contributions in the Last Year
  </text>
  <text x="836" y="28" text-anchor="end" fill="{t['text_muted']}" font-size="11" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">
    @{USERNAME}
  </text>

  {''.join(day_labels)}
  {''.join(rects)}

  <path d="{path_d}" stroke="{t['snake_glow']}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" opacity="0.38" class="snake-trail"/>
  <path d="{path_d}" stroke="{t['snake_head']}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" class="snake-trail"/>

  <text x="{legend_x - 32}" y="{legend_y + 9}" fill="{t['text_muted']}" font-size="10" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">Less</text>
  {legend_cells}
  <text x="{legend_x + 76}" y="{legend_y + 9}" fill="{t['text_muted']}" font-size="10" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">More</text>
</svg>
"""


OSS_BENTO_CONFIG = {
    "Tencent/teamai-cli": {
        "lines": [
            "打通团队级 Coding Agent 全命名空间资源的远程 push 推送，",
            "并修复多工具自定义配置路径 toolPaths 的逐项覆盖合并逻辑。",
        ],
    },
    "Tencent/BrowserSkill": {
        "lines": [
            "修复 Agent 浏览器扩展断连卡死与心跳闹钟丢失恢复机制，",
            "新增后台守护进程空闲超时环境变量与 Windows 跨盘符支持。",
        ],
    },
    "open-goat/pequalnp-proofs": {
        "summary": "派遣编码 Agent 参与全球开放协作的 P vs NP 形式化定理证明（Lean 4），自动化攻克并合入多组开放引理证明缺口。",
    },
}


def render_oss_bento_svg(metrics: dict, theme_name: str) -> str:
    """
    Renders a pixel-aligned 2+1 Bento Card SVG (860 x 322):
      - Top-Left  (x=1..423,   w=422, h=212): Tencent/teamai-cli
      - Top-Right (x=437..859, w=422, h=212): Tencent/BrowserSkill
      - Bottom    (x=1..859,   w=858, h=96 ): open-goat/pequalnp-proofs (exact combined width 422+14+422=858)
    """
    t = THEMES[theme_name]
    purple_bg = "#271c3c" if theme_name == "dark" else "#f5f0ff"
    purple_border = "#6e40c9" if theme_name == "dark" else "#d8b9ff"
    purple_text = "#d2a8ff" if theme_name == "dark" else "#8250df"
    del_color = "#f85149" if theme_name == "dark" else "#cf222e"

    by_repo = metrics["ext_by_repo"]
    left = by_repo.get("Tencent/teamai-cli", {
        "repo": "Tencent/teamai-cli", "stars": 6029, "merged": [], "merged_add": 0, "merged_del": 0
    })
    right = by_repo.get("Tencent/BrowserSkill", {
        "repo": "Tencent/BrowserSkill", "stars": 10985, "merged": [], "merged_add": 0, "merged_del": 0
    })
    bottom = by_repo.get("open-goat/pequalnp-proofs", {
        "repo": "open-goat/pequalnp-proofs", "stars": 409, "merged": [], "merged_add": 0, "merged_del": 0
    })

    def render_upper_card(ox: int, oy: int, entry: dict, desc_lines: list[str]) -> str:
        repo = entry["repo"]
        stars = fmt_num(entry["stars"])
        merged_prs = entry["merged"]
        mcnt = len(merged_prs)
        add_s = f"+{entry['merged_add']:,}"
        del_s = f"-{entry['merged_del']:,}"
        diff_w = max(136, int((len(add_s) + len(del_s) + 9) * 7.2 + 20))

        pr_elems = []
        max_prs = 4
        base_y = 143 if len(merged_prs) >= 3 else 148
        step_y = 18 if len(merged_prs) >= 3 else 22
        for idx, pr in enumerate(merged_prs[:max_prs]):
            py = base_y + idx * step_y
            clean_title = re.sub(r"\s*\(#\d+\)\s*$", "", pr["title"]).strip()
            if len(clean_title) > 35:
                clean_title = clean_title[:33] + ".."
            p_add = f"+{pr['additions']:,}"
            p_del = f"-{pr['deletions']:,}"
            pr_elems.append(
                f'<text x="20" y="{py}" font-size="11.2" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">'
                f'<tspan fill="{t["accent"]}" font-weight="600">#{pr["number"]}</tspan> '
                f'<tspan fill="{t["text_secondary"]}">{html.escape(clean_title)}</tspan>'
                f'</text>'
                f'<text x="402" y="{py}" text-anchor="end" font-size="10.8" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">'
                f'<tspan fill="{t["accent_3"]}">{p_add}</tspan>'
                f'<tspan fill="{t["text_muted"]}">/</tspan>'
                f'<tspan fill="{del_color}">{p_del}</tspan>'
                f'</text>'
            )

        return f"""  <g transform="translate({ox}, {oy})">
    <rect width="422" height="212" rx="12" fill="{t['bg']}" stroke="{t['border']}"/>
    <text x="20" y="30" fill="{t['accent']}" font-size="15" font-weight="700" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif">{html.escape(repo)}</text>
    <text x="402" y="30" text-anchor="end" fill="{t['text_secondary']}" font-size="12" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">★ {stars}</text>

    <!-- Merged count & diff pills -->
    <rect x="20" y="42" width="108" height="22" rx="11" fill="{purple_bg}" stroke="{purple_border}"/>
    <circle cx="33" cy="53" r="3.5" fill="{purple_text}"/>
    <text x="43" y="57" fill="{purple_text}" font-size="11" font-weight="700" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">{mcnt} Merged PRs</text>

    <rect x="136" y="42" width="{diff_w}" height="22" rx="11" fill="{t['card_bg']}" stroke="{t['border']}"/>
    <text x="{136 + diff_w / 2:.1f}" y="57" text-anchor="middle" font-size="11" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">
      <tspan fill="{t['accent_3']}" font-weight="700">{add_s}</tspan>
      <tspan fill="{t['text_muted']}"> / </tspan>
      <tspan fill="{del_color}" font-weight="600">{del_s}</tspan>
      <tspan fill="{t['text_secondary']}"> lines</tspan>
    </text>

    <!-- Concise work summary -->
    <text x="20" y="86" fill="{t['text_primary']}" font-size="12.3" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif">{html.escape(desc_lines[0])}</text>
    <text x="20" y="106" fill="{t['text_primary']}" font-size="12.3" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif">{html.escape(desc_lines[1])}</text>

    <line x1="20" y1="121" x2="402" y2="121" stroke="{t['grid']}"/>
    {''.join(pr_elems)}
  </g>"""

    # Bottom full-width strip (x=1, y=225, width=858 == 422 + 14 + 422, height=96)
    b_repo = bottom["repo"]
    b_stars = fmt_num(bottom["stars"])
    b_merged = sorted(bottom["merged"], key=lambda p: p["additions"], reverse=True)
    b_cnt = len(b_merged)
    b_add = f"+{bottom['merged_add']:,}"
    b_del = f"-{bottom['merged_del']:,}"

    pr_items = []
    for idx, pr in enumerate(b_merged[:8]):
        if idx < 4 and pr["additions"] >= 500:
            pr_items.append(
                f'<tspan fill="{t["accent"]}" font-weight="600">#{pr["number"]}</tspan>'
                f'<tspan fill="{t["text_muted"]}">(+{pr["additions"]:,})</tspan>'
            )
        else:
            pr_items.append(f'<tspan fill="{t["accent"]}" font-weight="600">#{pr["number"]}</tspan>')
    sep = f'<tspan fill="{t["text_muted"]}">  ·  </tspan>'
    b_pr_line = sep.join(pr_items)

    b_diff_w = max(195, int((len(b_add) + len(b_del) + 17) * 7.1 + 20))
    bottom_svg = f"""  <g transform="translate(1, 225)">
    <rect width="858" height="96" rx="12" fill="{t['card_bg']}" stroke="{t['border']}"/>
    <text x="20" y="28" fill="{t['accent']}" font-size="15" font-weight="700" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif">{html.escape(b_repo)}</text>
    <text x="235" y="28" fill="{t['text_secondary']}" font-size="12" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">★ {b_stars}</text>

    <!-- Right-aligned Merged & Lean 4 Lines pills on top row -->
    <rect x="{838 - b_diff_w - 116}" y="11" width="108" height="22" rx="11" fill="{purple_bg}" stroke="{purple_border}"/>
    <circle cx="{838 - b_diff_w - 103}" cy="22" r="3.5" fill="{purple_text}"/>
    <text x="{838 - b_diff_w - 93}" y="26" fill="{purple_text}" font-size="11" font-weight="700" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">{b_cnt} Merged PRs</text>

    <rect x="{838 - b_diff_w}" y="11" width="{b_diff_w}" height="22" rx="11" fill="{t['bg']}" stroke="{t['border']}"/>
    <text x="{838 - b_diff_w / 2:.1f}" y="26" text-anchor="middle" font-size="11" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">
      <tspan fill="{t['accent_3']}" font-weight="700">{b_add}</tspan>
      <tspan fill="{t['text_muted']}"> / </tspan>
      <tspan fill="{del_color}" font-weight="600">{b_del}</tspan>
      <tspan fill="{t['text_secondary']}"> lines (Lean 4)</tspan>
    </text>

    <text x="20" y="55" fill="{t['text_primary']}" font-size="12.5" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif">{html.escape(OSS_BENTO_CONFIG["open-goat/pequalnp-proofs"]["summary"])}</text>

    <text x="20" y="79" font-size="11.2" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">
      <tspan fill="{t['text_secondary']}">Merged PRs:  </tspan>{b_pr_line}
    </text>
  </g>"""

    left_svg = render_upper_card(1, 1, left, OSS_BENTO_CONFIG["Tencent/teamai-cli"]["lines"])
    right_svg = render_upper_card(437, 1, right, OSS_BENTO_CONFIG["Tencent/BrowserSkill"]["lines"])

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="322" viewBox="0 0 860 322" fill="none">
{left_svg}
{right_svg}
{bottom_svg}
</svg>
"""


def build_oss_markdown(metrics: dict) -> str:
    by_repo = metrics["ext_by_repo"]
    t_cnt = len(by_repo.get("Tencent/teamai-cli", {}).get("merged", []))
    b_cnt = len(by_repo.get("Tencent/BrowserSkill", {}).get("merged", []))
    p_cnt = len(by_repo.get("open-goat/pequalnp-proofs", {}).get("merged", []))
    q = f"is%3Apr+author%3A{USERNAME}+is%3Amerged"

    return (
        '<p align="center">\n'
        '  <picture>\n'
        '    <source media="(prefers-color-scheme: dark)" srcset="./assets/oss-dark.svg">\n'
        '    <source media="(prefers-color-scheme: light)" srcset="./assets/oss-light.svg">\n'
        '    <img alt="Open-Source Contributions Bento Cards" src="./assets/oss-dark.svg" width="100%">\n'
        '  </picture>\n'
        '</p>\n'
        '<p align="center">\n'
        f'  <sub>🔗 合入记录直达：<a href="https://github.com/Tencent/teamai-cli/pulls?q={q}">Tencent/teamai-cli ({t_cnt} Merged)</a>'
        f' &nbsp;·&nbsp; <a href="https://github.com/Tencent/BrowserSkill/pulls?q={q}">Tencent/BrowserSkill ({b_cnt} Merged)</a>'
        f' &nbsp;·&nbsp; <a href="https://github.com/open-goat/pequalnp-proofs/pulls?q={q}">open-goat/pequalnp-proofs ({p_cnt} Merged)</a></sub>\n'
        '</p>'
    )


def build_stars_markdown(metrics: dict) -> str:
    lists_by_name = {lst["name"]: lst for lst in metrics["lists"]}
    sections = []

    for list_key, (display_title, limit) in STAR_LIST_META.items():
        lst = lists_by_name.get(list_key)
        if not lst:
            continue
        raw_items = lst.get("items", {}).get("nodes", [])
        filtered = []
        for node in raw_items:
            nwo = (node.get("nameWithOwner") or "").strip()
            if not nwo or nwo.lower() in STAR_EXCLUDE_PATTERNS:
                continue
            filtered.append(node)

        if not filtered:
            continue

        # Sort external learning/tool lists by community stars so highest-signal resources lead
        if list_key in ("Learning", "Tools", "Open_Resource"):
            filtered.sort(key=lambda n: int(n.get("stargazerCount") or 0), reverse=True)

        total_valid = len(filtered)
        rows = [
            f"<details>",
            f"<summary><b>{display_title}</b>（精选 {min(limit, total_valid)} / {total_valid} 项）</summary>",
            "",
            "| 仓库 | 语言 | Stars | 简介 |",
            "| :--- | :---: | :---: | :--- |",
        ]
        for node in filtered[:limit]:
            nwo = node["nameWithOwner"]
            url = node.get("url") or f"https://github.com/{nwo}"
            lang = (node.get("primaryLanguage") or {}).get("name") or "-"
            stars = fmt_num(int(node.get("stargazerCount") or 0))
            desc = (node.get("description") or "—").replace("\n", " ").replace("|", "\\|").strip()
            if len(desc) > 68:
                desc = desc[:65] + "..."
            rows.append(f"| [`{nwo}`]({url}) | `{lang}` | ★ {stars} | {desc} |")
        rows.extend(["", "</details>"])
        sections.append("\n".join(rows))

    return "\n\n".join(sections)


def replace_block(content: str, marker: str, new_body: str) -> str:
    pattern = re.compile(
        rf"(<!-- {re.escape(marker)}:START -->).*?(<!-- {re.escape(marker)}:END -->)",
        re.DOTALL,
    )
    replacement = f"\\1\n{new_body}\n\\2"
    if not pattern.search(content):
        raise ValueError(f"Marker {marker} not found in README.md")
    return pattern.sub(replacement, content, count=1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Update GitHub Profile SVGs and README blocks.")
    parser.add_argument("--login", default=USERNAME)
    parser.add_argument(
        "--skip-snake",
        action="store_true",
        help="Skip generating fallback contribution snake SVG (use when Platane/snk generates it in CI).",
    )
    args = parser.parse_args()

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    user = fetch_github_data(args.login)
    metrics = compute_metrics(user)

    for theme in ("dark", "light"):
        (ASSETS_DIR / f"banner-{theme}.svg").write_text(render_banner_svg(metrics, theme), encoding="utf-8")
        (ASSETS_DIR / f"oss-{theme}.svg").write_text(render_oss_bento_svg(metrics, theme), encoding="utf-8")
        (ASSETS_DIR / f"stats-{theme}.svg").write_text(render_stats_svg(metrics, theme), encoding="utf-8")
        (ASSETS_DIR / f"langs-{theme}.svg").write_text(render_langs_svg(metrics, theme), encoding="utf-8")
        if not args.skip_snake or not (ASSETS_DIR / f"snake-{theme}.svg").exists():
            (ASSETS_DIR / f"snake-{theme}.svg").write_text(
                render_contrib_snake_svg(metrics, theme), encoding="utf-8"
            )

    if README_PATH.exists():
        readme_text = README_PATH.read_text(encoding="utf-8")
        if "<!-- AUTO-OSS:START -->" in readme_text:
            readme_text = replace_block(readme_text, "AUTO-OSS", build_oss_markdown(metrics))
        if "<!-- AUTO-STARS:START -->" in readme_text:
            readme_text = replace_block(readme_text, "AUTO-STARS", build_stars_markdown(metrics))
        README_PATH.write_text(readme_text, encoding="utf-8")

    print(
        f"Updated dashboard for @{args.login}: "
        f"{metrics['commits_1y']} commits, {metrics['total_prs']} PRs "
        f"({metrics['ext_merged']} merged upstream across {metrics['ext_repos_count']} repos), "
        f"{len(metrics['top_langs'])} languages."
    )


if __name__ == "__main__":
    main()
