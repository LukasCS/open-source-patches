# Pull request text for Godot #124472

## Title

```
Document the default points of `Gradient` and duplicate offsets in `add_point()`
```

## Body

```markdown
## What problem(s) does this PR solve?

- Closes #124472

## Additional information

A new `Gradient` already has two points, black at 0.0 and white at 1.0. `add_point(1.0, Color.BLACK)` adds a second point
at 1.0 next to the white one instead of replacing it, which is why the change in the issue seems to have no effect.

This adds the default points to the class description and a note to `add_point()` that it does not replace a point with
the same offset, with the way to change the existing point instead.
```

## Before opening (not part of the pull request text)

- Read every comment on the issue first. The comments were not read when this patch was made; a maintainer may already
  have asked for a different change.
- Godot's pull request template says: "Use of AI must be disclosed and should include a description of how it was used."
  Decide what to write there before opening.
- Target the `master` branch. Apply with `git am` on a branch of your fork.
