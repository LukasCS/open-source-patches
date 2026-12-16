# Pull request text for Playwright #44799

## Title

```
fix(test runner): apply tsconfig paths to .mts and .cts files without allowJs
```

## Body

```markdown
Fixes #44799

The transform treats a file as TypeScript only when its extension is `.ts` or `.tsx`. For `.mts` and `.cts` files it
therefore applies tsconfig `paths` only when `allowJs` is set, so an import such as `@lib/util` from `a.test.mts` is not
resolved and test discovery fails.

This change adds `.mts` and `.cts` to the list of TypeScript extensions in `transform.ts`.

Test: `should respect path resolver for .mts and .cts files w/o allowJs` in `tests/playwright-test/resolver.spec.ts`. It
fails without the change (0 of 2 tests found) and passes with it. The whole `resolver.spec.ts` passes.
```

## Before opening (not part of the pull request text)

- Playwright's CONTRIBUTING.md says a pull request needs an issue that a maintainer has assigned or approved for a
  community contributor; unsolicited pull requests are closed. Comment on the issue first, say you have a fix with a
  test, and wait for the go-ahead.
- Read every comment on the issue first. The comments were not read when this patch was made.
- Microsoft's contributor license agreement bot asks you to sign the CLA on the first pull request.
- Apply with `git am` on a branch of your fork, then run the commands in VERIFY.md again.
