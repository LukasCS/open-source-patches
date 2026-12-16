# Pull request text for Playwright #44794

## Title

```
fix(test runner): prefer an exact tsconfig path key over a wildcard key
```

## Body

```markdown
Fixes #44794

When tsconfig `paths` has both `"@ui*"` and `"@ui"`, an import of `@ui` should use the exact key, as TypeScript does.
The resolver picks the key with the longest prefix, and both keys have the prefix `@ui`, so the wildcard key listed
first wins.

This change gives an exact key (no `*`) precedence over every wildcard key.

Test: `should prefer an exact path key over a wildcard key with the same prefix` in
`tests/playwright-test/resolver.spec.ts`. It fails without the change (the import resolves to `lib/index`) and passes
with it. The whole `resolver.spec.ts` passes.
```

## Before opening (not part of the pull request text)

- Playwright's CONTRIBUTING.md says a pull request needs an issue that a maintainer has assigned or approved for a
  community contributor; unsolicited pull requests are closed. Comment on the issue first, say you have a fix with a
  test, and wait for the go-ahead.
- Read every comment on the issue first. The comments were not read when this patch was made.
- Microsoft's contributor license agreement bot asks you to sign the CLA on the first pull request.
- Apply with `git am` on a branch of your fork, then run the commands in VERIFY.md again.
