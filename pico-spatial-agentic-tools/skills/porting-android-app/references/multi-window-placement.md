# Multi-window Placement During Android Porting

Use this procedure for migrated flows that open detail, editor or auxiliary windows.
Keep all changes inside the platform/source boundary already recorded in Step 0.
This contract addresses automatic placement and geometry acceptance; it does not
start a managed workflow or grant permission to operate a device.

## Choose the Window Model Before Placement

- **Selected-item detail tied to the main task:** reuse one `Subwindow` and update
  its selected record. Reopening the same note focuses or updates the existing
  detail; repeated clicks must not create several copies at one side attachment.
- **Simultaneous independent document tasks:** use separate `WindowContainer`
  instances with stable record identities, independent editor state and explicit
  Close behavior. Allocate one occupied slot per active record. Reopening a record
  focuses its current instance; closing releases its slot for reuse.
- **One shared content surface:** use in-window navigation, tabs or a genuine
  master/detail layout. Do not label a `Row` of panels as independent windows.

Reuse the window-model guidance from `spatial-design-to-app` and the sizing rules
from `pico-spatial-app-designer`. `Subwindow` owns its side attachment; it is not an
arbitrarily positioned independent container. Use only attachment, sizing and
placement APIs verified for the selected SDK through `spatial-sdk-guideline`
and its selected version's API reference. Do not invent setters or assume system auto-placement
prevents overlap.

## Fit the Ensemble, Allocate Slots, Then Verify

1. Establish a neutral viewing pose and the usable region from the selected
   target's actual projection and viewport. Core windows use the existing design
   comfort zone of 65 degrees horizontal by 40 degrees vertical, constrained
   further by a smaller available viewport. These are design bounds, not a claimed
   device optical specification. Include the main window, attachments, title bars
   and controls in the occupancy calculation; a center inside the zone is insufficient.
2. Prefer a non-overlapping grid for several editable notes. Derive rows, columns,
   sizes and gaps from the measured usable region and readable/clickable minimums.
   The existing 56 dp multi-window gap is a design starting point, not a fixed
   screen-pixel or meter conversion. Reflow the main list and detail together;
   giving every window a full-size default does not make the ensemble fit.
3. A cascade may overlap only within an explicit, recorded frame-occlusion budget.
   Keep every title, Close/Back operation and essential reading/editing region
   visible. Use the actual front-to-back ordering; a depth offset alone does not
   prove that obscured content remains usable. The geometric checker conservatively
   sums foreground overlap areas, so its occlusion ratio is an upper bound.
4. Maintain a slot registry keyed by record/window identity. Allocate from currently
   free slots and constrain the complete new footprint to the usable region before
   opening it. Evaluate left/right or another grid cell rather than always adding
   a positive horizontal offset. Do not rely on an ever-growing index or wrap an
   index into an occupied slot. A subordinate `Subwindow` that cannot fit beside
   the main window needs a smaller readable ensemble, an available attachment on
   the other side, or in-window detail navigation.
5. Derive active-window capacity from available space and the UI minimums. When full,
   focus/reuse an existing record or provide tabs/explicit overflow selection. Keep
   drafts and document identity; do not silently close another note, pile windows
   onto the same location or make text/targets unusable. Preserve a user's manual
   position for an existing window; do not continuously recenter windows as the
   user moves their head.
6. Recompute affected allocation when the main window is resized/recentered or a
   slot is released. Validate again after each layout change. Follow the selected
   SDK's supported lifecycle; browser preview stage fitting and SpatialView-local
   Entity bounds do not establish headset field-of-view containment.

## Automatic Acceptance From Observed Footprints

Use `pico-cli-screenshot` for still FOV evidence and `pico-emulator-usage` for
authorized app/target preparation. Do not validate world placement from a single
isolated 2D layer capture. The capture and all geometry must describe the same
target, viewing pose, active-window set and settled layout state. Validate the
automatic first-open state before any manual dragging or camera adjustment.

Obtain complete projected outer corners from supported runtime measurements or
the actual FOV capture and its calibrated projection. Normalize coordinates to
that viewport: `(0, 0)` is top-left and `(1, 1)` is bottom-right. Include window
frames and chrome. Preserve unclipped corners when runtime geometry provides
them; do not clamp out-of-frame coordinates. If unseen corners or projection
cannot be established, report the state as unverified rather than inventing them.
An ROI around only visible content cannot establish a complete window footprint.

Record `expected_window_ids` from the active-window registry and compare it with
the observed inventory. Missing windows cannot be omitted to obtain a pass.
For a cascade, additionally record the observed `z_order` (larger is in front),
the allowed `max_occlusion_ratio`, and projected `protected_regions` named
`title`, `close` and `content`. Mark the whole essential reading/editing region,
not a small convenient point. All polygons use four ordered convex corners.

The input format is illustrated below. Numeric values are synthetic geometry,
not a target calibration or recommended window size:

```json
{
  "coordinate_space": "normalized-viewport",
  "capture_id": "after-open-note-a",
  "evidence_file": "observations/after-open-note-a.json",
  "projection_fov_deg": [90, 60],
  "layout": "grid",
  "expected_window_ids": ["main", "note-a"],
  "windows": [
    {
      "id": "main",
      "corners": [
        [0.22, 0.3],
        [0.46, 0.3],
        [0.46, 0.7],
        [0.22, 0.7]
      ]
    },
    {
      "id": "note-a",
      "corners": [
        [0.54, 0.3],
        [0.78, 0.3],
        [0.78, 0.7],
        [0.54, 0.7]
      ]
    }
  ]
}
```

Run the bundled checker from the actual resolved Skill directory, using paths
inside the selected port output for generated evidence:

```bash
python3 <skill-dir>/scripts/verify-window-layout.py --input window-layout.json --out window-layout-report.json
```

On Windows, use the installed Python command, for example:

```powershell
py -3 "<skill-dir>\scripts\verify-window-layout.py" --input window-layout.json --out window-layout-report.json
```

Exit code 0 with `passed: true` means the supplied geometry satisfies the chosen
policy. Exit code 1 reports out-of-viewport/comfort corners, grid overlap, cascade
occlusion, incomplete inventory or invalid measurement inputs. Polygon intersection
avoids treating disjoint rotated windows as overlapping merely because their
bounding rectangles overlap. The checker does not capture, identify or reposition
windows, authenticate supplied measurements, or prove content readability; retain
raw evidence and inspect the real UI alongside the report. Do not edit measured
input values to pass; fix app placement and collect a new observation.

## Required State Sequence and Handoff

- First open: main plus one detail, with the complete ensemble visible and usable.
- Reopen the same record: one stable detail identity, with no duplicate instance.
- Open several different records: main plus at least three details when concurrent
  documents are supported, or the declared smaller capacity plus its overflow path.
- Close a detail, then open/reopen another: a released slot is reused without
  overwriting another active record or losing draft state.
- Resize/recenter the main window: attachments and allocated windows remain valid
  after the supported layout change, without required manual dragging.

Keep one fresh observation and checker report per state, including state/target/pose
identity, active record IDs, strategy, capacity and fallback behavior. A successful
build, launch, source-only review or browser preview does not satisfy this runtime
acceptance. If any required state lacks measurement, projection or interaction
evidence, identify it as unverified. Do not report window placement success while
it requires user dragging, has unexplained missing windows, or fails geometry checks.
