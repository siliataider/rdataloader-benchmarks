#!/usr/bin/env python3
"""Build the dashboard of all RDataLoader benchmarks.

Reads benchmarks.json and, for each benchmark, the submodule's
rdataloader-benchmark/results/latest.json (if it exists), then:
  * rewrites the table between the dashboard markers in README.md
  * writes the GitHub Pages site to _site/index.html

Only uses the Python standard library, so it runs as is in the GitHub workflow.

    python tools/build_dashboard.py
"""

import html
import json
import pathlib

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
GITHUB_USER = "siliataider"
START, END = "<!-- dashboard:start -->", "<!-- dashboard:end -->"


def load():
    benchmarks = json.loads((ROOT_DIR / "benchmarks.json").read_text())
    for b in benchmarks:
        results = ROOT_DIR / "benchmarks" / b["name"] / "rdataloader-benchmark" / "results" / "latest.json"
        b["results"] = json.loads(results.read_text()) if results.is_file() else None
        repo = f"https://github.com/{GITHUB_USER}/{b['name']}"
        b["repo_url"] = f"{repo}/tree/rdataloader/rdataloader-benchmark"
        b["diff_url"] = f"{repo}/compare/{b['base']}...rdataloader"
    return benchmarks


def last_run(r):
    if not r:
        return "not run yet", ""
    return f"{r.get('date', '?')}, ROOT {r.get('root_version', '?')}", r.get("summary", "")


def origin_md(b):
    if b["upstream_url"]:
        return f"[{b['upstream']}]({b['upstream_url']})"
    return f"original code by {b['author']}"


def markdown_table(benchmarks):
    rows = [
        "| Benchmark | Training | What is compared | Original | Status | Last run | Result | Links |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for b in benchmarks:
        run, summary = last_run(b["results"])
        links = f"[code]({b['repo_url']}) · [changes]({b['diff_url']})"
        rows.append(
            f"| **{b['title']}** | {b['training']} | {b['compares']} | {origin_md(b)} | {b['status']} "
            f"| {run} | {summary} | {links} |"
        )
    return "\n".join(rows)


def results_html(r):
    table = (r or {}).get("table")
    if not table:
        return ""
    head = "".join(f"<th>{html.escape(str(c))}</th>" for c in table["columns"])
    body = "".join(
        "<tr>" + "".join(f"<td>{html.escape(str(v))}</td>" for v in row) + "</tr>" for row in table["rows"]
    )
    return f"<table class='results'><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def site(benchmarks):
    cards = []
    for b in benchmarks:
        r = b["results"]
        run, summary = last_run(r)
        upstream = (
            f"<a href='{b['upstream_url']}'>{html.escape(b['upstream'])}</a>"
            if b["upstream_url"]
            else f"original code by {html.escape(b['author'] or '')}"
        )
        machine = f" on {html.escape(r['machine'])}" if r and r.get("machine") else ""
        cards.append(
            f"""<section class='card'>
  <h2>{html.escape(b['title'])} <span class='status'>{html.escape(b['status'])}</span></h2>
  <p class='meta'>{html.escape(b['training'])} · {upstream}</p>
  <p>{html.escape(b['compares'])}</p>
  <p class='links'><a href='{b['repo_url']}'>Code and instructions</a> · <a href='{b['diff_url']}'>Changes for RDataLoader</a></p>
  <p class='meta'>Last run: {html.escape(run)}{machine}</p>
  <p><strong>{html.escape(summary)}</strong></p>
  {results_html(r)}
</section>"""
        )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>RDataLoader benchmarks</title>
<style>
  :root {{ --bg: #ffffff; --fg: #1b1f24; --muted: #59636e; --card: #f6f8fa; --border: #d1d9e0; --link: #0969da; }}
  @media (prefers-color-scheme: dark) {{
    :root {{ --bg: #0d1117; --fg: #e6edf3; --muted: #9198a1; --card: #151b23; --border: #3d444d; --link: #4493f8; }}
  }}
  body {{ background: var(--bg); color: var(--fg); font: 16px/1.5 system-ui, sans-serif; margin: 0 auto; max-width: 960px; padding: 24px 16px; }}
  a {{ color: var(--link); }}
  .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 4px 20px 16px; margin: 16px 0; overflow-x: auto; }}
  .meta {{ color: var(--muted); font-size: 14px; }}
  .status {{ border: 1px solid var(--border); border-radius: 12px; color: var(--muted); font-size: 13px; font-weight: normal; padding: 2px 10px; vertical-align: middle; }}
  .links {{ font-size: 14px; }}
  table.results {{ border-collapse: collapse; font-size: 14px; }}
  table.results th, table.results td {{ border: 1px solid var(--border); padding: 4px 8px; text-align: right; }}
  table.results th:first-child, table.results td:first-child {{ text-align: left; }}
</style>
</head>
<body>
<h1>RDataLoader benchmarks</h1>
<p>Real training workflows, each run with its original data loading and with ROOT's
<a href="https://root.cern/doc/master/group__Py__ML.html">RDataLoader</a>, using the latest ROOT from
<code>pip install root</code>. Each benchmark is a repository with an <code>rdataloader</code> branch.
Source: <a href="https://github.com/{GITHUB_USER}/rdataloader-benchmarks">rdataloader-benchmarks</a>.</p>
<p class='meta'>{len(benchmarks)} benchmarks. To run one, open its "Code and instructions" link.</p>
{"".join(cards)}
</body>
</html>
"""


def main():
    benchmarks = load()
    readme = ROOT_DIR / "README.md"
    text = readme.read_text()
    before, rest = text.split(START, 1)
    _, after = rest.split(END, 1)
    readme.write_text(f"{before}{START}\n{markdown_table(benchmarks)}\n{END}{after}")
    out = ROOT_DIR / "_site"
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(site(benchmarks))
    print(f"dashboard: {len(benchmarks)} benchmarks -> README.md, _site/index.html")


if __name__ == "__main__":
    main()
