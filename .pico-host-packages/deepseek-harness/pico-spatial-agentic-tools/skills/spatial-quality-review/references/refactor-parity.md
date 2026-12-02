# Behaviour-preserving refactor: protocol and evidence

Use this whenever findings are fixed by restructuring: splitting a large class, moving state,
extracting configuration, renaming packages, or aligning UI with the design system. The claim
"nothing changed for the user" needs evidence; a green build is not evidence.

Strength: **MUST** items apply to a parity claim within the declared scope. **IF** items apply only under the
stated condition. Everything else is a default you may replace with an equivalent.

## 1. Baseline before touching structure

- MUST: freeze the baseline. Commit or tag it (or copy the sources when there is no VCS), and
  keep the relevant build artifacts. Do not create a tag or modify source state merely to review
  if an existing revision/copy identifies the baseline.
- MUST: list the states you will compare, and the driver that reaches each one, **before**
  changing anything. Use whatever the project already has (UI automation and test tags,
  `pico-cli interact` with accessibility actions, deep links/intents). Add the smallest missing
  driver to the baseline only when a state cannot be reached repeatably; if you add a debug-only
  command channel, gate it with `BuildConfig.DEBUG` and add the same commands to the new code.
- IF content is time-driven or random (content whose steady state keeps changing with time or randomness; short UI transitions are not): the driver
  must be able to stop time at a given value and stop or seed the randomness, so captures are
  deterministic.
- IF the app registers `System`s or starts threads: log the thread running `System.update` once
  and record it.

## 2. Capture

- MUST: cover every screen, mode and overlay that the refactor touches, plus one state with the
  most content on screen. Write the list into the report. The number of states depends on the app.
- MUST: identical preconditions for both builds: the same install path (record whether it was an upgrade or a clean install, plus saved
  state and observed placement; neither install method guarantees identical placement), the same
  launch sequence, the same waits.
- IF the capture depends on head/camera pose (volumes, Full Space): use the supported capture/camera owner to reproduce pose where available.
  On hardware where pose cannot be reset programmatically, record the capture conditions and limits;
  do not imply an emulator camera override applies to the headset.
- IF values are smoothed over time: wait until they settle before stopping time. Record whether the driver freezes only story time or also
  simulation/smoothing; freezing a timeline does not necessarily freeze the frame loop.
- Avoid states that sit on a threshold (an auto-advance, snap or lock that fires by itself).

## 3. Compare

- `python3 -I scripts/pixel_diff.py <baseline_dir> <candidate_dir>` compares same-named PNGs and
  prints the mean difference, the pixels over the threshold, and their bounding box. The defaults
  (threshold 24/255, 50 pixels) are a starting point for emulator captures. Tune them per device.
  A clustered difference is a regression candidate requiring inspection; isolated pixels may
  also matter. Explain tolerances using captures, not a blanket noise assumption.
- MUST: run the app's main user journey once with normal timing (no stopped time, no debug
  shortcuts) and check the log for exceptions.
- IF claiming release parity or changing shrinker/build/packaging paths: install and launch the
  relevant release artifact. If unavailable, mark that scope NOT_VERIFIED; do not block an otherwise
  source-only review with unrelated deployment work.
- IF available: compare non-visual signals too (UI state values, trace sections, object or vertex
  counts).

## 4. Equivalence traps

Generic (any code):

| Trap                        | What happens                                                                    | Guard                                                   |
| --------------------------- | ------------------------------------------------------------------------------- | ------------------------------------------------------- |
| Recomposition keys          | moving state changes `remember` keys, so it resets at a different moment        | keep keys, or test the state across recomposition       |
| Semantics and test tags     | extracting a composable drops or changes `testTag`/semantics; automation breaks | keep ids, or list every rename                          |
| Flow/coroutine timing       | moving a collector or a scope changes when updates arrive or stop               | keep the scope owner; check lifecycle-bound collection  |
| Initialisation moment       | eager versus lazy init sees a different state                                   | initialise at the same lifecycle point, or make it pure |
| Defaults before measurement | layout values used before the container is measured                             | keep the old defaults as named constants                |
| Lifecycle fixes             | starting a provider only in the right space, or closing a Stage on dispose      | allowed, but report them as behaviour changes           |

IF the app builds geometry, colours or particles in code (procedural / ECS content):

| Trap                            | What happens                                                                                       | Guard                                                                 |
| ------------------------------- | -------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------- |
| Implicit quantisation           | a value cached through a packed type (8-bit colour, half float) is rounded; the replacement is not | reproduce the rounding explicitly and test it                         |
| Float operation order           | `a * b / c` becomes `a * (b / c)`                                                                  | keep expression order in moves; change maths separately               |
| Shared scratch buffers          | two helpers share a temporary; after the split, one overwrites the other                           | explicit scratch ownership; never hold a scratch result across a call |
| RNG call order                  | reordering changes which random numbers each consumer gets                                         | seed per consumer, or keep the order; stop randomness in captures     |
| Write order into shared buffers | writers of the same buffer run in a new order                                                      | keep and document the order                                           |

## 5. Report

- MUST: two separate lists. **Structural changes** (no user-visible effect, backed by the parity
  evidence) and **behaviour changes** (bug and lifecycle fixes, removed assets), each with its
  reason.
- MUST: keep automation ids (test tags, semantic ids, accessibility action names, debug commands),
  or list every rename.
- MUST NOT fix known issues that change behaviour silently inside a refactor. List them for a
  separate decision.

## 6. Keep the build green while moving

Suggested order:

1. Pure moves and named constants.
2. Extractions behind the old API.
3. Callers switched over.
4. UI and design-system changes, then the verifier.
5. Tests for the extracted logic.
6. Parity captures, the unfrozen journey and the release launch.

Build after each step.
