# Scene Plan Format

Read this reference only when the task explicitly requires an offline layout
plan or `.spatialsdk/scene_transforms.json` configuration. For a plan-only request the validated layout is the deliverable.
For implementation, carry it forward into scene authoring and runtime validation.

## Placement rules

Return the plan inline unless the user requests a file. For fixed geometry, check
units, parents, final bounds and clearances in a common coordinate space.

When placement depends on a window edge, describe the anchor and margin as a
function of the current safe region. For example, to leave a right gap of 10%
of the usable width, solve in the same owner space on every resize:

```text
gap = 0.10 * (safe.max.x - safe.min.x)
deltaX = safe.max.x - gap - visual.max.x
fitsX = visual.min.x + deltaX >= safe.min.x
```

Measure `visual` at the object's current position. Check all required gaps
and containment before applying any change. If an exact-size object cannot fit
with its required margin, report the conflicting axis and leave the transform
unchanged. Clamping to the opposite edge would silently lose the margin.

For aligned parent axes, a feasible move gives
`newPosition = currentPosition + (deltaX, 0, 0)`. Otherwise convert the delta
to parent space first. Check a second resize from the previous result.
Moving the desired right edge from 0.50 m to 0.45 m calls for a −0.05 m
correction. Repeating the same size should give zero correction.

A complete composition can keep fixed local offsets and adapt its root.
When using [runtime scene fit](runtime-scene-fit.md), restore the base pose
before measuring any delta that will be added to the base position.

## Numeric transform files

Use the requested path or default to `.spatialsdk/scene_transforms.json` for a
requested transform file. Save only verified numeric transforms. When a runtime
dimension is unknown, return the rule and identify the missing measurement.
Keep illustrative values out of the accepted configuration.

## Minimum Contract

```json
{
  "schemaVersion": 1,
  "sceneContext": {
    "description": "...",
    "coordinateSpace": "sceneRoot-local",
    "axes": { "x": "right", "y": "up", "z": "front" },
    "assumptions": []
  },
  "sceneDimensionsMeters": {
    "min": [0, 0, 0],
    "max": [0, 0, 0],
    "size": [0, 0, 0]
  },
  "regions": [
    {
      "id": "independent-region-id",
      "source": "accepted design contract",
      "boundsMeters": {
        "min": [0, 0, 0],
        "max": [0, 0, 0]
      }
    }
  ],
  "elements": [
    {
      "id": "entity-id",
      "parent": "sceneRoot",
      "semanticRole": "body",
      "scalePolicy": "uniform-flexible",
      "sourcePath": "asset.ext",
      "originalBounds": {
        "min": [0, 0, 0],
        "max": [0, 0, 0],
        "units": "verified-source-unit",
        "evidence": "inspection method"
      },
      "finalBoundsMeters": {
        "min": [0, 0, 0],
        "max": [0, 0, 0]
      },
      "transform": {
        "translationMeters": [0, 0, 0],
        "rotationDegreesXYZ": [0, 0, 0],
        "scaleXYZ": [1, 1, 1]
      },
      "relationships": [
        {
          "type": "contained-by",
          "regionId": "independent-region-id",
          "boundsScope": "body"
        }
      ]
    }
  ]
}
```

Extensions may add fields but must not rename or omit the minimum fields.
Express each Entity transform in its declared parent's coordinate space. Keep
source-coordinate bounds distinct from final meter-space runtime bounds.
Use `uniform-flexible` as the default scale policy. Use `exact-size` or
`non-scalable` only when the asset or accepted requirement says so, and record a
no-fit conflict rather than changing that scale. Keep permitted regions in a
separate region collection or other independently sourced extension; do not
derive a region by unioning it with the target it validates.

List assumptions only for decisions that the accepted scene contract allows the
agent to make. Do not use `assumptions` to legitimize guessed source units,
bounds, pivots, or asset orientation.

If required evidence is missing, report the blocker and optionally show a
null-bearing draft in the response. Do not save that draft as the accepted
configuration, and do not claim that producing this file implements the scene.
