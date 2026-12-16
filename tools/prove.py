"""Re-measures every number the README states, from the logs in runs/ (or from fresh runs).

python tools/prove.py                                  # read the saved logs in runs/ and compare with README.md
python tools/prove.py --rerun-playwright PATH          # first re-run the Playwright checks (tools/rerun_playwright.sh)
python tools/prove.py --rerun-godot PATH               # first re-run the Godot doc checks and the PCRE2 probe
Exit code 0 means every number in the README matches what the logs show.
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

GODOT = [117631, 124472, 126546, 122177, 119628, 117799]


def counts(name):
    return build_site.pw_counts((ROOT / "runs" / name).read_text(encoding="utf-8", errors="replace"))


def rerun_godot(path):
    src = json.loads((ROOT / "data" / "issues.source.json").read_text(encoding="utf-8"))
    base = next(i["base"] for i in src["issues"] if i["project"] == "Godot")
    for n in GODOT:
        subprocess.run(["git", "checkout", "-q", "--force", "--detach", base], cwd=path, check=True)
        patch = next((ROOT / "patches" / f"godot-{n}").glob("0001-*.patch"))
        subprocess.run(["git", "apply", str(patch)], cwd=path, check=True)
        files = subprocess.run(["git", "diff", "--name-only"], cwd=path, capture_output=True, text=True).stdout.split()
        log = ["$ python3 doc/tools/make_rst.py --dry-run doc/classes modules platform"]
        r = subprocess.run([sys.executable, "doc/tools/make_rst.py", "--dry-run", "doc/classes", "modules", "platform"],
                           cwd=path, capture_output=True, text=True)
        log += [line for line in re.sub(r"\x1b\[[0-9;]*m", "", r.stdout + r.stderr).splitlines()
                if line and "code sample" not in line][-5:] + [f"exit {r.returncode}"]
        for f in (f for f in files if f.endswith(".xml")):
            r = subprocess.run(["xmllint", "--noout", "--schema", "doc/class.xsd", f], cwd=path, capture_output=True, text=True)
            log += [f"$ xmllint --noout --schema doc/class.xsd {f}", (r.stdout + r.stderr).strip(), f"exit {r.returncode}"]
        (ROOT / "runs" / f"godot-{n}-doccheck.log").write_text("\n".join(log) + "\n", encoding="utf-8", newline="\n")
    subprocess.run(["git", "checkout", "-q", "--force", "--detach", base], cwd=path, check=True)
    r = subprocess.run([str(ROOT / "patches/godot-117799/pcre-probe/build_and_run.sh"), str(path)], capture_output=True, text=True)
    (ROOT / "runs" / "godot-117799-pcre-probe.log").write_text(
        "$ patches/godot-117799/pcre-probe/build_and_run.sh <godot checkout at 4e91a806>\n" + r.stdout + r.stderr + f"exit {r.returncode}\n", encoding="utf-8", newline="\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rerun-playwright")
    ap.add_argument("--rerun-godot")
    a = ap.parse_args()
    if a.rerun_playwright:
        subprocess.run(["bash", str(ROOT / "tools" / "rerun_playwright.sh"), a.rerun_playwright], check=False)
    if a.rerun_godot:
        rerun_godot(pathlib.Path(a.rerun_godot).resolve())

    data = build_site.build()
    runs = [r for i in data["issues"] for r in i["runs"]]
    measured = {
        "resolver.spec.ts with the 44799 change": f"{counts('playwright-44799-with-fix.log').get('passed', 0)} passed",
        "resolver.spec.ts with the 44794 change": f"{counts('playwright-44794-with-fix.log').get('passed', 0)} passed",
        "expect-misc.spec.ts in Chromium with the 44800 change": f"{counts('playwright-44800-with-fix.log').get('passed', 0)} passed",
        "to-match-aria-snapshot.spec.ts in Chromium with the 44797 change": f"{counts('playwright-44797-with-fix.log').get('passed', 0)} passed",
        "new tests failing without the change (44799, 44794, 44800, 44797)":
            "{} of 4 fixes".format(sum(any('failed without the change' in r['result'] for r in i['runs']) for i in data['issues'])),
        "Godot patches with no class reference warnings": "{} of 6".format(sum(
            'No warnings or errors found' in (ROOT / 'runs' / f'godot-{n}-doccheck.log').read_text(encoding="utf-8") for n in GODOT)),
        "Godot RegEx unit test cases with the 117799 change": "{} passed".format(re.findall(
            r"test cases:\s+(\d+) \|\s+\d+ passed \| 0 failed", (ROOT / 'runs' / 'godot-117799-engine-tests.log').read_text(encoding="utf-8").split('== patched')[1])[0]),
        "Godot unit test cases that fail both with and without the 117799 change": str(sum(
            1 for line in (ROOT / 'runs' / 'godot-117799-engine-tests.log').read_text(encoding="utf-8").split('== patched')[1].splitlines() if line.startswith('  failed: '))),
        "saved checks passed": f"{sum(r['result'].startswith('pass') for r in runs)} of {len(runs)}",
        "saved checks not run": f"{sum(r['result'].startswith('not run') for r in runs)}",
    }
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    ok = True
    for what, value in measured.items():
        found = f"| {what} | {value} |" in readme
        ok &= found
        print(f"{'PASS' if found else 'FAIL'}  {what}: {value}" + ("" if found else "  (README.md says something else)"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
