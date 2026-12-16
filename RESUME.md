Open-source patches - ten prepared fixes for open Playwright and Godot issues, with tests and a tracker page | TypeScript, Playwright, C++, Godot, Python, GitHub Actions

- Fixed 4 open Playwright bugs in the test runner's tsconfig resolver and in two expect matchers; each new test failed without the change and the changed spec files passed with it (35, 35, 66 and 39 tests).
- Wrote 6 Godot class reference fixes from reading the engine source, with a C probe of the bundled PCRE2 10.49 to confirm the 255-character lookbehind limit; all 6 pass Godot's class reference checker.
- Built a static tracker page from the saved test logs, with checks that every patch applies to its upstream base commit (20 of 20 checks) and a Chromium page check (8 of 8).

Skills it proves: open-source contribution (reading a large code base, finding a cause, writing a fix in the project's style, regression tests, following CONTRIBUTING rules and pull request templates), TypeScript, Playwright's own test suites, Godot's class reference, C, Python, Docker, GitHub Actions and Pages.
