# Open-source patches

Ten fixes for open issues in two tools I use, Playwright and Godot, each prepared as a patch file with a test or a
documentation check and a pull request text, plus a tracker page that shows where each one stands.

**Tracker page:** https://lukascs.github.io/open-source-patches/

Status on 2026-12-16: **10 prepared, 0 pull requests opened, 0 merged.** The pull requests are opened by hand from the
LukasCS account, one at a time, after each project's rules below are met. When one is opened, set its `status` and
`pr_url` in `data/status.json` and the page shows it.

## Why it proves the skill

Contributing to an existing open-source project means reading someone else's large code base, finding the cause of a
reported problem, writing a change in that project's style, proving it with a test that fails before the change, and
following the project's contribution rules. Each patch here does that in a real, current repository:

| Project | Issue | What the patch does | Proof |
|---|---|---|---|
| Playwright | [#44799](https://github.com/microsoft/playwright/issues/44799) | tsconfig `paths` now apply to `.mts` and `.cts` test files | new test fails without the change, passes with it |
| Playwright | [#44794](https://github.com/microsoft/playwright/issues/44794) | an exact tsconfig `paths` key wins over a wildcard key, as in TypeScript | new test fails without the change, passes with it |
| Playwright | [#44800](https://github.com/microsoft/playwright/issues/44800) | `toHaveJSProperty` keeps retrying when a parent property is `null` | 2 new tests fail without the change, pass with it |
| Playwright | [#44797](https://github.com/microsoft/playwright/issues/44797) | `toMatchAriaSnapshot` checks `[active]` | new test fails without the change, passes with it |
| Godot | [#117631](https://github.com/godotengine/godot/issues/117631) | `get_travel()` description says what is really returned (4 classes) | class reference checker, XML schema |
| Godot | [#124472](https://github.com/godotengine/godot/issues/124472) | `Gradient` default points; `add_point()` does not replace a point | class reference checker, XML schema |
| Godot | [#126546](https://github.com/godotengine/godot/issues/126546) | bitwise operators work only on `int` in GDScript, not `bool` | class reference checker, XML schema |
| Godot | [#122177](https://github.com/godotengine/godot/issues/122177) | when the `AudioStreamPlayer3D` attenuation filter acts | class reference checker, XML schema |
| Godot | [#119628](https://github.com/godotengine/godot/issues/119628) | what `Logger._log_error()` receives from `push_error()` | class reference checker, XML schema |
| Godot | [#117799](https://github.com/godotengine/godot/issues/117799) | `RegEx` lookbehinds are limited to 255 characters; unit test added | checker, schema, PCRE2 built and probed, engine unit tests |

### How the issues were chosen

The plan asked for issues labelled "good first issue" or "help wanted" in Playwright, FastAPI, Ollama and Godot. On
2026-12-16 the GitHub search API found such issues only in Ollama, and none was free: #12954 and #10333 each already had
8 or more open pull requests, and #4072 was assigned. Playwright had 27 open issues and none carried those labels;
FastAPI had one open issue (its roadmap) and takes bug reports in GitHub Discussions; Godot had none with those labels.

So these ten are small open issues with no assignee and no pull request that mentions them (checked with the search API
on 2026-12-16, saved in `data/issue-check-2026-12-16.jsonl`), chosen because each has a clear fix that can be tested.
None of them carries a beginner label. FastAPI and Ollama have no patch, and the page says why.

## Run it

```
python tools/see_it_run.py
```

It checks the ten patch folders, the author of every patch, that each patch names its issue, that there are no
attribution lines or other e-mail addresses, and that the page data rebuilds from the saved logs. Options:

- `--apply` also fetches the two upstream base commits with git and checks that every patch applies cleanly
  (`--playwright-repo PATH` and `--godot-repo PATH` use local clones instead of GitHub).
- `--browser` also opens the page in Chromium and checks what a visitor sees (needs `npm ci` and a Playwright
  Chromium: `npx playwright install chromium`).

To see the page locally: `python -m http.server -d site 8000` and open http://127.0.0.1:8000/.

## Measured numbers

All from runs on 2026-12-16 on Linux. The logs are in `runs/`; `python tools/prove.py` reads them again and compares
each number with this table.

| Measured | Result |
|---|---|
| resolver.spec.ts with the 44799 change | 35 passed |
| resolver.spec.ts with the 44794 change | 35 passed |
| expect-misc.spec.ts in Chromium with the 44800 change | 66 passed |
| to-match-aria-snapshot.spec.ts in Chromium with the 44797 change | 39 passed |
| new tests failing without the change (44799, 44794, 44800, 44797) | 4 of 4 fixes |
| Godot patches with no class reference warnings | 6 of 6 |
| Godot RegEx unit test cases with the 117799 change | 19 passed |
| Godot unit test cases that fail both with and without the 117799 change | 22 |
| saved checks passed | 32 of 33 |
| saved checks not run | 1 |

Commands (run inside the upstream clone, at the base commit with the patch applied):

- Playwright test-runner tests: `npm run ttest -- tests/playwright-test/resolver.spec.ts`
- Playwright browser tests, inside `mcr.microsoft.com/playwright:v1.66.0-noble`:
  `npx playwright test --config=tests/library/playwright.config.ts --project=chromium-page tests/page/expect-misc.spec.ts`
- Godot: `python3 doc/tools/make_rst.py --dry-run doc/classes modules platform` and
  `xmllint --noout --schema doc/class.xsd <changed file>`
- All Playwright checks at once, before and after each change: `tools/rerun_playwright.sh /path/to/playwright`
- PCRE2 probe for #117799: `patches/godot-117799/pcre-probe/build_and_run.sh /path/to/godot`
- Godot engine build and unit tests for #117799, at the base commit and with the patch:
  `patches/godot-117799/engine-tests/build_and_test.sh /path/to/godot` (needs `pip install scons zstandard`)

The one check not run is the Firefox attempt for #44797 (see below).

## Tested versions

- Playwright repository at commit `780888d4ffb6a553fc81089ef3aaa36639bfc176` (main, 2026-12-16)
- Godot repository at commit `4e91a806c8bd3b28659ab27f64f79a7e8697b58c` (master, 2026-12-16), bundled PCRE2 10.49
- Node 22.23.5 for the build and the test-runner tests; Node 26.15.0 and Chromium 1259 inside
  `mcr.microsoft.com/playwright:v1.66.0-noble` for the browser tests and the page check (npm `playwright` 1.66.0)
- Python 3.13.18, libxml2 2.9.14 (`xmllint`), gcc 13.3.0, Docker 29.10.1
- SCons 4.11.1 and Python zstandard 0.26.0 for the Godot build; Godot's own doctest 2.5.3 for its unit tests

## Not run yet

- **Playwright tests in Firefox and WebKit.** The browser builds in the Playwright image (Firefox 1586) do not match the
  ones this Playwright commit pins (Firefox 1588), and downloading browsers from cdn.playwright.dev was refused by the
  network where this was built. The attempt is in `runs/playwright-44797-firefox-attempt.log`.
- **Playwright on Windows and macOS**, and the full lint and type check (`npm run flint`) and full test suites: only
  the changed files and the changed spec files were checked.
- **The full Godot engine.** The engine and its unit tests were built for #117799, but as a test binary with only the
  `regex` module and no display, audio or 3D physics. In that build 22 GUI, 3D physics and network test cases fail, the
  same 22 with and without the patch (`runs/godot-117799-engine-tests.log`). The other five Godot patches change
  documentation only, so they were not built.
- **Godot behaviour in a running engine** (for example the audio filter in #122177): the explanations come from reading
  the engine source, as each pull request text says.
- **The issue comments** were not read (only the issue text and labels), so a maintainer may already have asked for
  something else. Read them before opening.
- **No pull request has been opened.**

## Before opening each pull request

- **Playwright** (CONTRIBUTING.md): a pull request needs an issue that a maintainer has assigned or approved for a
  community contributor, otherwise it is closed. Comment on the issue, say there is a fix with a test, and wait. Sign
  Microsoft's contributor license agreement when the bot asks. Commit messages already follow their semantic format.
- **Godot**: the pull request template asks that the use of AI be disclosed, with a description of how it was used.
  Decide what to write there. Target `master`.
- Apply with `git am patches/<project>-<issue>/0001-*.patch` on a branch of a fork, rerun the commands above, then copy
  the title and body from `PR.md`.

## Layout

```
patches/<project>-<issue>/   0001-*.patch (git format-patch), PR.md (title, body, steps before opening)
data/issues.source.json      the ten issues, what each patch changes, the checks and what was not run
data/issue-check-*.jsonl     issue state from the GitHub search API on 2026-12-16
data/status.json             prepared / opened / merged, and the pull request link
runs/                        logs of every check
site/                        the tracker page (static; site/data and site/patches are built by tools/build_site.py)
tools/                       see_it_run.py, prove.py, build_site.py, rerun_playwright.sh, page_check.mjs, shots.mjs
```

## License

The tracker page and tools are MIT (see LICENSE). Each patch changes an upstream project and is offered under that
project's license: Apache-2.0 for Playwright, MIT for Godot.
