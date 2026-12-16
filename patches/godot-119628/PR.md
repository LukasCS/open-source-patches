# Pull request text for Godot #119628

## Title

```
Document the `Logger._log_error()` parameters for `push_error()` and `push_warning()`
```

## Body

```markdown
## What problem(s) does this PR solve?

- Closes #119628

## Additional information

`push_error()` and `push_warning()` report through `ERR_PRINT` and `WARN_PRINT`, so `Logger._log_error()` receives the
engine function, file and line that report the message, the message itself in `code`, and an empty `rationale`. The
note says this and points to `script_backtraces` for the script location. This documents the current behaviour; changing
the behaviour (the issue is also labelled enhancement) is left to a separate change.
```

## Before opening (not part of the pull request text)

- Read every comment on the issue first. The comments were not read when this patch was made; a maintainer may already
  have asked for a different change.
- Godot's pull request template says: "Use of AI must be disclosed and should include a description of how it was used."
  Decide what to write there before opening.
- Target the `master` branch. Apply with `git am` on a branch of your fork.
