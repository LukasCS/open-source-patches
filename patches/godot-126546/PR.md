# Pull request text for Godot #126546

## Title

```
Document that bitwise operators do not work with `bool` in GDScript
```

## Body

```markdown
## What problem(s) does this PR solve?

- Closes #126546

## Additional information

`|`, `&` and `^` (and `|=`, `&=`, `^=`) are registered only for `int` operands (`core/variant/variant_op.cpp`), so using
them on two `bool` values is an error. The issue was labelled documentation; this adds a note to the `bool` class
reference that names the operators and shows `or` and `and` as the way to write the same thing.
```

## Before opening (not part of the pull request text)

- Read every comment on the issue first. The comments were not read when this patch was made; a maintainer may already
  have asked for a different change.
- Godot's pull request template says: "Use of AI must be disclosed and should include a description of how it was used."
  Decide what to write there before opening.
- Target the `master` branch. Apply with `git am` on a branch of your fork.
