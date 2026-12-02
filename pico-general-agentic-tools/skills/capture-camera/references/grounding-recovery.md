# Grounding Recovery

Apply this policy inside the current camera session after each fresh probe or prepared view.

| Feedback or observation                                                                       | Required Agent action                                                                          |
| --------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| Subject rectangle includes support, scenery, or another object                                | Re-mark the named subject from the fresh image; do not move the camera yet.                    |
| Subject is clipped or within the required edge margin                                         | Reset and retry a smaller bounded probe offset.                                                |
| Probe baseline is too small or rays are nearly parallel                                       | Reset and increase the bounded probe offset while the subject remains complete.                |
| Probe baseline is too large or the target leaves the frame                                    | Reset and decrease the bounded probe offset.                                                   |
| Side or vertical rays do not intersect consistently                                           | Reinspect coordinate orientation and same-subject rectangles, collect fresh probes, and refit. |
| Prepared view contains the wrong subject or rotates around a support                          | Discard the geometry, tighten the semantic members, and reground.                              |
| Subject is complete but too large, too small, or off-center                                   | Submit fresh members with `refine: true`, then re-screenshot and reevaluate.                   |
| A refine changes scale in the correct direction but remains outside the requested composition | Continue with another fresh refine; never guess a fixed radius.                                |
| A recoverable CLI input guard rejects missing or stale evidence                               | Collect the named fresh evidence and retry the unchanged natural-language goal.                |
| Device, transport, or rendering failure repeats without new usable evidence                   | Preserve the last evidence, clean up, and report the actual blocker.                           |

Do not stop after the first recoverable grounding, baseline, ray-intersection, edge-margin,
framing, or stale-frame rejection. Do not claim success from Pose geometry alone. Continue until
the requested media passes visual inspection, or until repeated fresh evidence shows no progress
and identifies a concrete non-recoverable blocker. Keep retries bounded and evidence-driven: never
repeat the same rectangle, probe distance, or stale frame after it has already failed.

## Initial Orbit Distance

For the first target frame, a complete subject that is merely larger than the requested composition
does not trigger an automatic retreat from a parallax estimate. It stays at the measured current
radius; only a fresh post-move semantic `refine` can authorize a retreat.

For an animated target (`--animated`), the initial fit also never approaches: a probe-time rectangle
cannot prove clearance while the subject keeps moving toward the camera. The radius stays at the
measured reference distance and `geometry.framing.adjustment` reports `hold`. Use a fresh post-move
rectangle with `refine: true` to authorize any new composition, and inspect the preserved recording
because a fitted pivot and acknowledged poses do not prove continuous visibility.

## Probe Reference Consistency

For views requiring a validation ray, collect the initial and wider probes from the same
reference view before moving to the prepared front or orbit view. Use each returned frame's
actual `pose` with that frame's rectangles. A shared top-level `originalPose` is the session's
restoration reference; it does not prove that two probe runs began at the same current pose.
Check the origin frames, not only this shared field, when combining observations.

For example, initial probe → centered front move → wider probe mixes two reference views.
If this produces a lateral-axis rejection, restore the intended reference or reacquire a coherent
probe set from one current view; do not rotate or rewrite recorded poses to make validation pass.
Reinspect the subject if deployment, window placement or animation changed in between.
A valid held target can still serve later views in the same unchanged session: this check does
not require fresh probes before every screenshot or repeated view. Keep acquisition, movement
and selected captures together in the reusable plan/script when preparing repeated observations.

## Target Schema

```json
{
  "members": [
    [0.2, 0.3, 0.5, 0.7],
    [0.6, 0.4, 0.8, 0.6]
  ],
  "animated": false,
  "framing": "medium",
  "observations": [
    {
      "pose": { "position": [0, 0, 0], "rotation": [1, 0, 0, 0] },
      "members": [
        [0.2, 0.3, 0.5, 0.7],
        [0.6, 0.4, 0.8, 0.6]
      ]
    },
    {
      "pose": { "position": [0.2, 0, 0], "rotation": [1, 0, 0, 0] },
      "members": [
        [0.15, 0.3, 0.45, 0.7],
        [0.55, 0.4, 0.75, 0.6]
      ]
    }
  ]
}
```

Example values demonstrate the schema; derive all members and poses from current-session images.

## Target Reuse and Stale Geometry

For a new or invalidated target, complete grounding and composition from fresh visual evidence without
precomputed rectangles, Poses, pivots, radii from an unverified earlier camera session. A change of
Agent alone does not invalidate a target: reuse the validated target and plan in the same unchanged
camera session, checking the actual subject and requested view. Reground when the subject, placement,
reference pose or session has changed; do not transfer stale geometry across those changes.
