# Pull request text for Playwright #44797

## Title

```
fix(expect): check the active attribute in toMatchAriaSnapshot
```

## Body

```markdown
Fixes #44797

`toMatchAriaSnapshot` parses `[active]` in the template but `matchesNode` never compares it, so a snapshot that says a
button is `[active]` also matches when another element has focus.

This change compares `active` in the same way as `checked`, `disabled`, `expanded`, `level` and `pressed`.

Test: `AR-178 should match the active attribute` in `tests/page/to-match-aria-snapshot.spec.ts` focuses one of two
buttons and checks that `[active]` matches only the focused one and that `[active=false]` does not match it. It fails
without the change. `tests/registry.md` is updated with the new ID.
```

## Before opening (not part of the pull request text)

- Playwright's CONTRIBUTING.md says a pull request needs an issue that a maintainer has assigned or approved for a
  community contributor; unsolicited pull requests are closed. Comment on the issue first, say you have a fix with a
  test, and wait for the go-ahead.
- Read every comment on the issue first. The comments were not read when this patch was made.
- Microsoft's contributor license agreement bot asks you to sign the CLA on the first pull request.
- Apply with `git am` on a branch of your fork, then run the commands in VERIFY.md again.
