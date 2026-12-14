#!/usr/bin/env python3
"""Build the dashboard of all RDataLoader benchmarks.

Reads benchmarks.json and, for each benchmark with a repository, the submodule's
rdataloader-benchmark/results/latest.json (if it exists), then:
  * rewrites the table between the dashboard markers in README.md
  * writes the GitHub Pages site to _site/index.html, from the tools/dashboard.html template

Only uses the Python standard library, so it runs as is in the GitHub workflow.

    python tools/build_dashboard.py
"""

import datetime
import json
import pathlib

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
GITHUB_USER = "siliataider"
START, END = "<!-- dashboard:start -->", "<!-- dashboard:end -->"
STATUS = {"done": "✓ PoC done", "in progress": "⟳ in progress", "scoping": "○ scoping"}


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


def markdown_table(benchmarks):
    rows = ["| Experiment | Use case | Result | Status | Links |", "|---|---|---|---|---|"]
    previous = None
    for b in benchmarks:
        experiment = f"**{b['experiment']}**" if b["experiment"] != previous else ""
        previous = b["experiment"]
        links = f"[code]({b['repo_url']}) · [changes]({b['diff_url']})" if b["name"] else ""
        rows.append(f"| {experiment} | {b['use_case']} | {b['result']} | {STATUS[b['status']]} | {links} |")
    return "\n".join(rows)


def main():
    benchmarks = load()

    readme = ROOT_DIR / "README.md"
    before, rest = readme.read_text().split(START, 1)
    _, after = rest.split(END, 1)
    readme.write_text(f"{before}{START}\n{markdown_table(benchmarks)}\n{END}{after}")

    # "</" is escaped so that no text from the data can close the <script> element
    data = json.dumps(benchmarks, ensure_ascii=False).replace("</", "<\\/")
    page = (ROOT_DIR / "tools" / "dashboard.html").read_text()
    page = page.replace("__DATA__", data).replace("__BUILD_DATE__", datetime.date.today().isoformat())
    out = ROOT_DIR / "_site"
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(page)
    print(f"dashboard: {len(benchmarks)} use cases -> README.md, _site/index.html")


if __name__ == "__main__":
    main()
