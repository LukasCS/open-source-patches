# Pull request text for Godot #117631

## Title

```
Clarify what `get_travel()` returns in collision results
```

## Body

```markdown
## What problem(s) does this PR solve?

- Closes #117631

## Additional information

The description of `get_travel()` said "travel before collision". The value returned is the motion the body actually
made up to the collision point, and it includes any recovery motion that first moved the body out of an overlapping
body (in GodotPhysics 2D and 3D and in Jolt, travel is the safe fraction of the motion plus the recovery). The new text
says this and points to `get_remainder()` for the part of the motion that was not made.

Changed in the four classes that expose the method: `KinematicCollision2D`, `KinematicCollision3D`,
`PhysicsTestMotionResult2D` and `PhysicsTestMotionResult3D`.
```

## Before opening (not part of the pull request text)

- Read every comment on the issue first. The comments were not read when this patch was made; a maintainer may already
  have asked for a different change.
- Godot's pull request template says: "Use of AI must be disclosed and should include a description of how it was used."
  Decide what to write there before opening.
- Target the `master` branch. Apply with `git am` on a branch of your fork.
