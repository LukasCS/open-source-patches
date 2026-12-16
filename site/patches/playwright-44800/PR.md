# Pull request text for Playwright #44800

## Title

```
fix(expect): keep retrying toHaveJSProperty when a parent property is null
```

## Body

```markdown
Fixes #44800

`toHaveJSProperty('record.amount', 42)` walks the property path with `in`. When `record` is `null` at the moment of a
check, `'amount' in null` throws a TypeError, and the assertion fails at once instead of retrying until the timeout.

This change stops the walk when a parent value is `null` or not an object and reports the property as `undefined`, so
the assertion keeps retrying and, if the value never appears, fails with `Received: undefined`.

Tests in `tests/page/expect-misc.spec.ts`:
- `EX-331 retry nested when a parent is null`: `record` changes from `null` to `{ amount: 42 }` after 300 ms; the
  assertion passes.
- `EX-332 fail nested when a parent stays null`: the assertion times out and the message shows `Received: undefined`.

Both fail without the change (TypeError: Cannot read properties of null). `tests/registry.md` is updated with the two
new IDs.
```

## Before opening (not part of the pull request text)

- Playwright's CONTRIBUTING.md says a pull request needs an issue that a maintainer has assigned or approved for a
  community contributor; unsolicited pull requests are closed. Comment on the issue first, say you have a fix with a
  test, and wait for the go-ahead.
- Read every comment on the issue first. The comments were not read when this patch was made.
- Microsoft's contributor license agreement bot asks you to sign the CLA on the first pull request.
- Apply with `git am` on a branch of your fork, then run the commands in VERIFY.md again.
