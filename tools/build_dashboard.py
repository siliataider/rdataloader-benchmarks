#!/usr/bin/env python3
"""Build the dashboard of all RDataLoader benchmarks, inside README.md.

Reads benchmarks.json and, for each benchmark with a repository, the submodule's
rdataloader-benchmark/results/latest.json (if it exists), then writes:
  * assets/summary-{light,dark}.svg   the summary tiles
  * assets/speedup-{light,dark}.svg   the speedup chart
  * the dashboard between the markers in README.md: both images (they follow the reader's
    GitHub theme) and the table of use cases, where each use case expands to its details.

GitHub does not run scripts in a README, so the interactive parts are the ones GitHub keeps:
<details> elements and theme-aware <picture> images.

Only uses the Python standard library, so it runs as is in the GitHub workflow.

    python tools/build_dashboard.py
"""

import html
import json
import math
import pathlib

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT_DIR / "assets"
GITHUB_USER = "siliataider"
START, END = "<!-- dashboard:start -->", "<!-- dashboard:end -->"
STATUS = {"done": "✓ PoC done", "in progress": "⟳ in progress", "scoping": "○ scoping"}
FONT = "system-ui, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"

# Colours from the dataviz reference palette: series slot 1 (blue) and GitHub-like surfaces
THEMES = {
    "light": {"surface": "#ffffff", "border": "#d1d9e0", "ink": "#1f2328", "ink2": "#59636e",
              "grid": "#e7e7e7", "axis": "#c2c2c2", "bar": "#257de0", "range": "#b6d5f8"},
    "dark": {"surface": "#0d1117", "border": "#3d444d", "ink": "#f0f6fc", "ink2": "#9198a1",
             "grid": "#303030", "axis": "#474747", "bar": "#338ced", "range": "#1757ac"},
}


def load():
    benchmarks = json.loads((ROOT_DIR / "benchmarks.json").read_text())
    for b in benchmarks:
        b["results"] = None
        if not b["name"]:
            continue
        repo = f"https://github.com/{GITHUB_USER}/{b['name']}"
        b["repo_url"] = f"{repo}/tree/rdataloader/rdataloader-benchmark"
        b["diff_url"] = f"{repo}/compare/{b['base']}...rdataloader"
        results = ROOT_DIR / "benchmarks" / b["name"] / "rdataloader-benchmark" / "results" / "latest.json"
        if results.is_file():
            b["results"] = json.loads(results.read_text())
    return benchmarks


def fmt_x(v):
    return f"{v:.0f}×" if float(v).is_integer() else f"{v:.1f}×"


# ----------------------------------------------------------------------------- SVG images

def summary_svg(benchmarks, t):
    speeds = [b["speedup"]["max"] for b in benchmarks if b["speedup"]]
    tiles = [
        (str(len(benchmarks)), "use cases"),
        (str(len({b["experiment"] for b in benchmarks})), "experiments and projects"),
        (str(sum(b["status"] == "done" for b in benchmarks)), "proofs of concept done"),
        (str(sum(bool(b["name"]) for b in benchmarks)), "rerunnable repositories"),
        (f"up to {fmt_x(max(speeds))}" if speeds else "–", "faster data loading"),
    ]
    W, H, gap = 900, 96, 12
    w = (W - gap * (len(tiles) - 1)) / len(tiles)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
           f'font-family="{FONT}" role="img" aria-label="Summary">']
    for i, (value, label) in enumerate(tiles):
        x = i * (w + gap)
        out.append(f'<rect x="{x + 0.5:.1f}" y="0.5" width="{w - 1:.1f}" height="{H - 1}" rx="10" '
                   f'fill="{t["surface"]}" stroke="{t["border"]}"/>')
        out.append(f'<text x="{x + 16:.1f}" y="44" font-size="28" font-weight="600" fill="{t["ink"]}">'
                   f'{html.escape(value)}</text>')
        out.append(f'<text x="{x + 16:.1f}" y="72" font-size="13" fill="{t["ink2"]}">{html.escape(label)}</text>')
    out.append("</svg>")
    return "\n".join(out)


def speedup_svg(benchmarks, t):
    data = [b for b in benchmarks if b["speedup"]]
    W, row_h, top, bottom, label_w, right = 900, 40, 34, 50, 170, 90
    plot_w = W - label_w - right
    H = top + len(data) * row_h + bottom
    xmax = max(6, math.ceil(max(b["speedup"]["max"] for b in data)))

    def x(v):
        return label_w + v / xmax * plot_w

    def bar(a, b_, cy, bh=18, r=4):
        # square at the baseline, rounded data end
        return (f"M{a:.1f},{cy - bh / 2} H{b_ - r:.1f} Q{b_:.1f},{cy - bh / 2} {b_:.1f},{cy - bh / 2 + r} "
                f"V{cy + bh / 2 - r} Q{b_:.1f},{cy + bh / 2} {b_ - r:.1f},{cy + bh / 2} H{a:.1f} Z")

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
           f'font-family="{FONT}" role="img" aria-label="Speedup over the original data loading">',
           f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="{t["surface"]}" stroke="{t["border"]}"/>',
           f'<text x="16" y="22" font-size="14" font-weight="600" fill="{t["ink"]}">Speedup over the original data loading</text>']
    plot_bottom = top + len(data) * row_h
    for tick in range(xmax + 1):
        out.append(f'<line x1="{x(tick):.1f}" x2="{x(tick):.1f}" y1="{top}" y2="{plot_bottom}" stroke="{t["grid"]}"/>')
        out.append(f'<text x="{x(tick):.1f}" y="{plot_bottom + 16}" font-size="12" text-anchor="middle" '
                   f'fill="{t["ink2"]}">{tick}×</text>')
    out.append(f'<line x1="{x(1):.1f}" x2="{x(1):.1f}" y1="{top}" y2="{plot_bottom}" stroke="{t["ink2"]}" stroke-dasharray="3 3"/>')
    for i, b in enumerate(data):
        cy = top + i * row_h + row_h / 2
        lo, hi = b["speedup"]["min"], b["speedup"]["max"]
        out.append(f'<text x="{label_w - 12}" y="{cy + 4}" font-size="13" text-anchor="end" fill="{t["ink"]}">'
                   f'{html.escape(b["title"])}</text>')
        if hi > lo:
            out.append(f'<path d="{bar(x(0), x(lo), cy)}" fill="{t["bar"]}"/>')
            out.append(f'<path d="{bar(x(lo) + 2, x(hi), cy)}" fill="{t["range"]}"/>')
            label = f"{fmt_x(lo)}–{fmt_x(hi)}"
        else:
            out.append(f'<path d="{bar(x(0), x(hi), cy)}" fill="{t["bar"]}"/>')
            label = fmt_x(hi)
        out.append(f'<text x="{x(hi) + 8:.1f}" y="{cy + 4}" font-size="13" font-weight="600" fill="{t["ink"]}">{label}</text>')
    out.append(f'<line x1="{x(0):.1f}" x2="{x(0):.1f}" y1="{top}" y2="{plot_bottom}" stroke="{t["axis"]}"/>')
    note = "Dashed line: same speed as the original loading (1×)."
    if any(b["speedup"]["max"] > b["speedup"]["min"] for b in data):
        note += " Light part of a bar: range over the measured configurations."
    out.append(f'<text x="16" y="{H - 12}" font-size="12" fill="{t["ink2"]}">{html.escape(note)}</text>')
    out.append("</svg>")
    return "\n".join(out)


def picture(name, alt):
    return (f'<picture>\n  <source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">\n'
            f'  <img alt="{html.escape(alt)}" src="assets/{name}-light.svg" width="100%">\n</picture>')


# ----------------------------------------------------------------------------- README table

def rich(text):
    """Escape the text and turn **...** into bold."""
    parts = html.escape(text).split("**")
    return "".join(f"<b>{p}</b>" if i % 2 else p for i, p in enumerate(parts))


def details(b):
    items = []
    if b["training"]:
        items.append(("Training", html.escape(b["training"])))
    if b["compares"]:
        items.append(("What is compared", html.escape(b["compares"])))
    if b["upstream_url"]:
        items.append(("Original project", f'<a href="{b["upstream_url"]}">{html.escape(b["upstream"])}</a>'))
    elif b["author"]:
        items.append(("Original code", f"by {html.escape(b['author'])}"))
    if b["name"]:
        items.append(("Rerun it", f'<a href="{b["repo_url"]}">code and instructions</a> · '
                                  f'<a href="{b["diff_url"]}">changes for RDataLoader</a>'))
    else:
        items.append(("Repository", "not created yet"))
    if b.get("links"):
        items.append(("Related", " · ".join(f'<a href="{l["url"]}">{html.escape(l["label"])}</a>' for l in b["links"])))
    r = b["results"]
    items.append(("Last run", f"{html.escape(r['date'])}, ROOT {html.escape(r['root_version'])}"
                              + (f", {html.escape(r['machine'])}" if r.get("machine") else "")
                  if r else "not run yet"))
    body = "<br>".join(f"<b>{k}:</b> {v}" for k, v in items)
    if r and r.get("table"):
        head = "".join(f"<th>{html.escape(str(c))}</th>" for c in r["table"]["columns"])
        rows = "".join("<tr>" + "".join(f"<td>{html.escape(str(v))}</td>" for v in row) + "</tr>"
                       for row in r["table"]["rows"])
        body += f"<table><tr>{head}</tr>{rows}</table>"
    return body


def html_table(benchmarks):
    out = ["<table>", "<tr><th>Experiment</th><th>Use case <sub>(click for details)</sub></th><th>Result</th><th>Status</th></tr>"]
    previous = None
    for b in benchmarks:
        experiment = f"<b>{html.escape(b['experiment'])}</b>" if b["experiment"] != previous else ""
        previous = b["experiment"]
        out.append(
            f"<tr><td>{experiment}</td>"
            f"<td><details><summary><b>{html.escape(b['use_case'])}</b></summary>{details(b)}</details></td>"
            f"<td>{rich(b['result'])}</td>"
            f"<td nowrap>{STATUS[b['status']]}</td></tr>"
        )
    out.append("</table>")
    return "\n".join(out)


def main():
    benchmarks = load()
    ASSETS.mkdir(exist_ok=True)
    for mode, theme in THEMES.items():
        (ASSETS / f"summary-{mode}.svg").write_text(summary_svg(benchmarks, theme))
        (ASSETS / f"speedup-{mode}.svg").write_text(speedup_svg(benchmarks, theme))

    without = [b["title"] for b in benchmarks if not b["speedup"]]
    dashboard = "\n\n".join([
        picture("summary", "Summary of the benchmarks"),
        picture("speedup", "Speedup over the original data loading, per benchmark"),
        f"<sub>No speedup number yet: {html.escape(', '.join(without))}.</sub>" if without else "",
        html_table(benchmarks),
    ])
    readme = ROOT_DIR / "README.md"
    before, rest = readme.read_text().split(START, 1)
    _, after = rest.split(END, 1)
    readme.write_text(f"{before}{START}\n{dashboard}\n{END}{after}")
    print(f"dashboard: {len(benchmarks)} use cases -> README.md, assets/*.svg")


if __name__ == "__main__":
    main()
