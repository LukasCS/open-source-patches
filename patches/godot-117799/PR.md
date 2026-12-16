# Pull request text for Godot #117799

## Title

```
Document the length limit of lookbehind assertions in `RegEx`
```

## Body

```markdown
## What problem(s) does this PR solve?

- Closes #117799

## Additional information

The bundled PCRE2 (10.49, built with `MAX_VARLOOKBEHIND` 255) refuses a lookbehind that can match more than 255
characters: `(?<=^.{0,256})` gives "branch too long in variable-length lookbehind assertion" and `(?<=^.*)` gives
"length of lookbehind assertion is not limited". `compile()` then returns an error. This adds a note to the `RegEx`
class reference.

Lookaheads have no such limit: with PCRE2 10.49 built with Godot's defines, `a(?=.{0,256}$)` and `a(?=.{0,1000}$)` both
match. The lookahead case in the issue title was not reproduced.

A unit test in `tests/core/string/test_regex.cpp` checks that a 255-character lookbehind compiles and matches, that
256 and `.*` fail to compile, and that a long lookahead matches.
```

## Before opening (not part of the pull request text)

- Read every comment on the issue first. The comments were not read when this patch was made; a maintainer may already
  have asked for a different change.
- Godot's pull request template says: "Use of AI must be disclosed and should include a description of how it was used."
  Decide what to write there before opening.
- Target the `master` branch. Apply with `git am` on a branch of your fork.
- The new test was run: in a Godot test build, 19 of 19 RegEx test cases pass with this patch and the other unit tests
  fail or pass the same way as without it (`runs/godot-117799-engine-tests.log` in this project).
