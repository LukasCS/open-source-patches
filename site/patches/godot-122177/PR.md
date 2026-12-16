# Pull request text for Godot #122177

## Title

```
Document when the `AudioStreamPlayer3D` attenuation filter applies
```

## Body

```markdown
## What problem(s) does this PR solve?

- Closes #122177

## Additional information

The strength of the attenuation filter is computed from the volume that reaches the listener, which includes
`volume_db` and the `max_distance` fade, not only the distance attenuation model. So the filter can still change the sound
when `attenuation_model` is `ATTENUATION_DISABLED`. The note says this and that setting `attenuation_filter_cutoff_hz`
to 20500 turns the filter off.

From reading `audio_stream_player_3d.cpp`: with `volume_db` 0 and `max_distance` 0, the high-shelf gain is 1, which
leaves the sound unchanged. This was read in the code, not measured in a running engine.
```

## Before opening (not part of the pull request text)

- Read every comment on the issue first. The comments were not read when this patch was made; a maintainer may already
  have asked for a different change.
- Godot's pull request template says: "Use of AI must be disclosed and should include a description of how it was used."
  Decide what to write there before opening.
- Target the `master` branch. Apply with `git am` on a branch of your fork.
