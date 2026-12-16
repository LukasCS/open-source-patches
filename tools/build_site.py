"""Builds site/data/issues.json from data/issues.source.json, the saved issue check and the saved run logs,
and copies each patch and pull request text into site/patches/ so the static page can show them.

python tools/build_site.py
"""
import json
import pathlib
import re
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"

BEFORE = {
    "Playwright": ["Comment on the issue and wait until a maintainer assigns it or approves a community fix (CONTRIBUTING.md).",
                   "Read the issue's comments; they were not read when the patch was made.",
                   "Sign Microsoft's contributor license agreement when the bot asks."],
    "Godot": ["Read the issue's comments; they were not read when the patch was made.",
              "Godot's pull request template asks that AI use be disclosed; decide what to write there.",
              "Target the master branch."],
}


def exits():
    out = {}
    for line in (ROOT / "runs" / "rerun-summary.txt").read_text(encoding="utf-8").splitlines():
        m = re.match(r"(.+): exit (\d+)$", line.strip())
        if m:
            out[m.group(1)] = int(m.group(2))
    return out


def pw_counts(text):
    return {k: int(n) for n, k in re.findall(r"^\s+(\d+) (passed|failed|skipped|flaky|did not run)", text, re.M)}


def first_error(text):
    for pat in (r"TypeError: [^\n]+", r"Expected: [^\n]+\n\s+Received: [^\n]+", r"Error: [^\n]+"):
        m = re.search(pat, text)
        if m:
            return " ".join(m.group(0).split())
    return ""


def result(run, ex):
    log = (ROOT / run["log"]).read_text(encoding="utf-8", errors="replace")
    kind = run["kind"]
    if kind == "pw":
        c = pw_counts(log)
        if run["expect"] == "fail":
            if c.get("failed", 0) > 0 and c.get("passed", 0) == 0:
                return f"pass: the new test failed without the change ({c['failed']} failed; {first_error(log)})"
            return f"fail: expected the new test to fail without the change, got {c}"
        if c.get("passed", 0) > 0 and not c.get("failed") and not c.get("flaky"):
            return f"pass: {c['passed']} passed, 0 failed"
        return f"fail: {c}"
    if kind == "exit":
        code = ex.get(run["summary"])
        return "pass: exit code 0" if code == 0 else f"fail: exit code {code}"
    if kind == "doccheck":
        return "pass: no warnings or errors" if "No warnings or errors found" in log else "fail: see log"
    if kind == "xmllint":
        return "pass: validates" if f"{run['file']} validates" in log else "fail: see log"
    if kind == "probe":
        ok = ("(?<=^.{0,255})a          match at 0" in log and "(?<=^.{0,256})a          compile error 200" in log
              and "(?<=^.*)a                compile error 125" in log and "a(?=.{0,1000}$)          match at 0" in log)
        return ("pass: 255 characters compiles and matches; 256 and .* fail to compile; a 1000-character lookahead matches"
                if ok else "fail: see log")
    if kind == "engine-regex":
        base, patched = log.split("== patched", 1)
        ok = ("test cases:  18 |  18 passed | 0 failed" in base and "test cases:  19 |  19 passed | 0 failed" in patched
              and "test cases: 1 | 1 passed | 0 failed" in patched)
        return ("pass: 18 RegEx test cases pass without the change; 19 pass with it, and the new one is among them"
                if ok else "fail: see log")
    if kind == "engine-all":
        m = [c for c in re.findall(r"test cases:\s+(\d+) \|\s+(\d+) passed \|\s+(\d+) failed", log) if int(c[0]) > 1000]
        same = "same failing test cases with and without the patch: yes" in log
        if len(m) == 2 and same and "build exit 0" in log:
            (t0, p0, f0), (t1, p1, f1) = m
            return (f"pass: {p1} of {t1} test cases pass with the change ({p0} of {t0} without it); "
                    f"the {f1} that fail are the same with and without it (GUI, 3D physics and network tests in a build with no display)")
        return "fail: see log"
    if kind == "notrun":
        m = re.search(r"Executable doesn't exist at (\S+)", log)
        return "not run: " + (f"browser build {m.group(1).split('/')[2]} is not in the image" if m else "see log")
    raise ValueError(kind)


def build():
    src = json.loads((ROOT / "data" / "issues.source.json").read_text(encoding="utf-8"))
    check = {r["number"]: r for r in map(json.loads, (ROOT / "data" / "issue-check-2026-12-16.jsonl").read_text(encoding="utf-8").splitlines())}
    ex = exits()
    status = json.loads((ROOT / "data" / "status.json").read_text(encoding="utf-8"))
    out_issues = []
    shutil.rmtree(SITE / "patches", ignore_errors=True)
    for it in src["issues"]:
        c = check[it["number"]]
        d = f"{it['project'].lower()}-{it['number']}"
        pdir = ROOT / "patches" / d
        patch = sorted(pdir.glob("0001-*.patch"))[0]
        (SITE / "patches" / d).mkdir(parents=True)
        shutil.copy(patch, SITE / "patches" / d / patch.name)
        shutil.copy(pdir / "PR.md", SITE / "patches" / d / "PR.md")
        st = status.get(str(it["number"]), {"status": "prepared", "pr_url": None})
        out_issues.append({
            "project": it["project"], "number": it["number"], "title": c["title"], "url": c["url"],
            "labels": c["labels"], "state_checked": c["state"], "assignees": c["assignees"],
            "pull_requests_mentioning": c["pull_requests_mentioning"], "comments": c["comments"], "kind": it["kind"], "change": it["change"],
            "files": it["files"], "base_commit": it["base"], "run_date": src["run_date"],
            "runs": [{"what": r["what"], "command": r["command"], "result": result(r, ex), "log": r["log"]} for r in it["runs"]],
            "not_run": it["not_run"], "before_opening": BEFORE[it["project"]],
            "patch": f"patches/{d}/{patch.name}", "pr_text": f"patches/{d}/PR.md",
            "status": st["status"], "pr_url": st["pr_url"],
        })
    data = {"checked": src["checked"], "search": src["search"], "projects_without_patch": src["projects_without_patch"],
            "issues": out_issues}
    (SITE / "data").mkdir(exist_ok=True)
    (SITE / "data" / "issues.json").write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8", newline="\n")
    return data


if __name__ == "__main__":
    d = build()
    print(f"site/data/issues.json: {len(d['issues'])} issues, "
          f"{sum(r['result'].startswith('pass') for i in d['issues'] for r in i['runs'])} checks passed")
