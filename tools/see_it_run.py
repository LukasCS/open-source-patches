"""Shows that the ten prepared patches and the tracker page are in order, one check per line.
Exit code 0 means every check that ran passed.

python tools/see_it_run.py                 # files, authors, issue numbers, page data rebuilt from the saved logs
python tools/see_it_run.py --apply         # also: each patch applies cleanly to its upstream base commit
                                           #   (fetches the two base commits with git into .upstream/; --playwright-repo and
                                           #   --godot-repo take a local clone instead of the GitHub URL)
python tools/see_it_run.py --browser       # also: open the page in Chromium (needs `npm ci` and a Playwright Chromium)
"""
import argparse
import json
import pathlib
import re
import subprocess
import sys

# Windows: npm and npx are .cmd files that subprocess finds only by full path, and program
# output is UTF-8 while Python reads it as the Windows code page by default.
if sys.platform == "win32":
    import shutil as _shutil
    _subprocess_run = subprocess.run
    _subprocess_popen = subprocess.Popen

    def _win_args(cmd, kw):
        if isinstance(cmd, (list, tuple)) and cmd and not kw.get("shell"):
            found = _shutil.which(str(cmd[0]))
            if found:
                cmd = [found, *cmd[1:]]
        if kw.get("text") or kw.get("universal_newlines"):
            kw.setdefault("encoding", "utf-8")
            kw.setdefault("errors", "replace")
        return cmd, kw

    def _run(cmd, *args, **kw):
        cmd, kw = _win_args(cmd, kw)
        return _subprocess_run(cmd, *args, **kw)

    class _Popen(_subprocess_popen):
        def __init__(self, cmd, *args, **kw):
            cmd, kw = _win_args(cmd, kw)
            super().__init__(cmd, *args, **kw)

    subprocess.run = _run
    subprocess.Popen = _Popen


ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_site  # noqa: E402

AUTHOR = "LukasCS <212008074+LukasCS@users.noreply.github.com>"
UPSTREAM = {"Playwright": "https://github.com/microsoft/playwright", "Godot": "https://github.com/godotengine/godot"}
results = []


def check(name, ok, detail=""):
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))


def git(*args, cwd=None):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--browser", action="store_true")
    ap.add_argument("--playwright-repo", default=UPSTREAM["Playwright"], help="URL or local path to fetch from")
    ap.add_argument("--godot-repo", default=UPSTREAM["Godot"], help="URL or local path to fetch from")
    a = ap.parse_args()

    src = json.loads((ROOT / "data" / "issues.source.json").read_text(encoding="utf-8"))
    issues = src["issues"]
    dirs = sorted(p.name for p in (ROOT / "patches").iterdir() if p.is_dir())
    want = sorted(f"{i['project'].lower()}-{i['number']}" for i in issues)
    check("10 patch folders, one for each issue in data/issues.source.json", dirs == want and len(dirs) == 10, ", ".join(dirs))

    patches = {d: sorted((ROOT / "patches" / d).glob("0001-*.patch")) for d in dirs}
    check("each folder has exactly one patch file and a PR.md",
          all(len(p) == 1 for p in patches.values()) and all((ROOT / "patches" / d / "PR.md").exists() for d in dirs))

    authors = {re.search(r"^From: (.+)$", p[0].read_text(encoding="utf-8"), re.M).group(1) for p in patches.values()}
    check("every patch is authored by LukasCS with the GitHub no-reply address", authors == {AUTHOR}, ", ".join(authors))

    bad = []
    for d, p in patches.items():
        n = d.split("-")[1]
        text = p[0].read_text(encoding="utf-8") + (ROOT / "patches" / d / "PR.md").read_text(encoding="utf-8")
        if f"Fixes #{n}" not in text and f"Closes #{n}" not in text:
            bad.append(d)
    check("each patch or its pull request text names its own issue (Fixes #N or Closes #N)", not bad, ", ".join(bad) or "10 of 10")

    files = [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts and "node_modules" not in p.parts
             and ".upstream" not in p.parts and p.suffix not in {".png"}]
    attribution = [str(p.relative_to(ROOT)) for p in files
                   if re.search("co-" "authored-by|gener" "ated with|gener" "ated by", p.read_text(encoding="utf-8", errors="ignore"), re.I)]
    check("no attribution or co-author lines in any file", not attribution,
          ", ".join(attribution) or f"{len(files)} files read")
    emails = set()
    for p in files:
        emails |= set(re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", p.read_text(encoding="utf-8", errors="ignore")))
    emails = {e for e in emails if not e.endswith("users.noreply.github.com") and not re.match(r"\d", e.split("@")[1])}
    check("no e-mail address other than the GitHub no-reply address", not emails, ", ".join(sorted(emails)) or "none found")

    built = build_site.build()
    on_disk = json.loads((ROOT / "site" / "data" / "issues.json").read_text(encoding="utf-8"))
    check("site/data/issues.json is rebuilt from the saved logs without differences", built == on_disk)
    runs = [r for i in built["issues"] for r in i["runs"]]
    passed = sum(r["result"].startswith("pass") for r in runs)
    notrun = sum(r["result"].startswith("not run") for r in runs)
    failed = [f"{i['number']}: {r['what']}" for i in built["issues"] for r in i["runs"] if r["result"].startswith("fail")]
    check("every saved check passed, or is listed as not run", not failed,
          f"{passed} passed, {notrun} not run" + (f"; failed: {failed}" if failed else ""))
    before_after = [i["number"] for i in built["issues"] if any("failed without the change" in r["result"] for r in i["runs"])]
    check("each Playwright fix has a new test that failed without the change and passes with it",
          sorted(before_after) == sorted(i["number"] for i in issues if i["project"] == "Playwright"),
          ", ".join(map(str, before_after)))
    statuses = {i["status"] for i in built["issues"]}
    pr_ok = all(i["pr_url"] is None or re.match(rf"^https://github\.com/{'microsoft/playwright' if i['project'] == 'Playwright' else 'godotengine/godot'}/pull/\d+$", i["pr_url"])
                for i in built["issues"])
    check("status of each issue is one of prepared, opened, merged, closed, and pull request links point to the right repository",
          statuses <= {"prepared", "opened", "merged", "closed"} and pr_ok, ", ".join(sorted(statuses)))

    if a.apply:
        cache = ROOT / ".upstream"
        for proj, url in (("Playwright", a.playwright_repo), ("Godot", a.godot_repo)):
            base = next(i["base"] for i in issues if i["project"] == proj)
            repo = cache / proj.lower()
            if not (repo / ".git").exists():
                repo.mkdir(parents=True, exist_ok=True)
                git("init", "-q", cwd=repo)
            if git("cat-file", "-e", base + "^{commit}", cwd=repo).returncode != 0:
                r = git("fetch", "-q", "--depth", "1", url, base, cwd=repo)
                if r.returncode:
                    check(f"fetch {proj} base commit {base[:12]}", False, r.stderr.strip()[:200])
                    continue
            git("checkout", "-q", "--force", base, cwd=repo)
            for i in (i for i in issues if i["project"] == proj):
                d = f"{proj.lower()}-{i['number']}"
                r = git("apply", "--check", str(patches[d][0]), cwd=repo)
                check(f"{d} applies cleanly to {proj} {base[:12]}", r.returncode == 0, r.stderr.strip()[:200])

    if a.browser:
        r = subprocess.run(["node", str(ROOT / "tools" / "page_check.mjs")], cwd=ROOT, capture_output=True, text=True)
        for line in r.stdout.splitlines():
            ok = line.startswith("PASS")
            results.append(ok)
            print(line)
        if r.returncode and "FAIL" not in r.stdout:
            check("page check in Chromium", False, (r.stderr or r.stdout).strip()[-300:])

    print(f"\n{sum(results)} of {len(results)} checks passed")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
