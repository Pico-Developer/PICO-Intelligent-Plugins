# Seven focus areas

Review direction, not a rule catalogue. Each area says why it matters in a Spatial app, which
questions the reviewer asks, what usually goes wrong, how bad it is, and **what to look up**. The
API facts (which call is `@MainThread`, which resource needs `close()`, which manifest key is
required) live in the SDK knowledge base and the owning skills. Look them up for the project's
SDK line at review time (`knowledge-lookup.md`); do not review from memory.

When a sample supplies the disputed fact, verify its version and context through the knowledge
lookup protocol. This file supplies review questions, not replacement SDK API documentation.

F1–F7 are directions, not a mandatory order. Prioritize actual impact and exposure; security
and release failures can be more urgent than structural or lifecycle observations.

Which areas to weight, by what the app has:

| The app has…                                                        | Weight up                                                         |
| ------------------------------------------------------------------- | ----------------------------------------------------------------- |
| only 2D windows                                                     | F1 for owned resources; F2 for async/UI/recomposition; F3, F4, F7 |
| 3D content (`SpatialView`, models, custom meshes)                   | F1, F2, F4 (geometry values)                                      |
| a Full Space Stage, tracking, ML, custom Systems                    | F1, F2 fully; F7 (permissions, comfort)                           |
| logic that decides behaviour (rules, parsers, math, state machines) | F3, F6                                                            |
| a shared phone + XR APK or a ported app                             | F7 (platform guards, entry)                                       |

---

## F1 Resource and lifecycle leaks

**Why here:** Spatial content holds native and GPU objects (entities, meshes, materials, textures,
audio, bundles, tracking providers, Systems, subscriptions). Containers are opened, closed,
resized and reopened in normal use, and cleanup may be owned by the app, a container or the SDK; determine which.
A leak is invisible on the first open and grows with every reopen.

**Ask:**

1. For every acquire in the changed code, where is the release, and does it run on the same
   owner's end of life (composable dispose, ViewModel cleared, container/Stage close)?
2. Does a second entry (recomposition, reopen, back navigation, resume) acquire again without
   releasing the first?
3. Does anything long-lived (singleton, companion, static cache, application scope) hold a
   reference to something owned by a container?
4. After a suspension, is the parent / owner still valid before the result is attached?
5. Are coroutine scopes, listeners, callbacks and receivers tied to a lifecycle, not to `GlobalScope`
   or a never-cancelled job?
6. Is anything SDK-side created inside per-frame, recolour or input code instead of once?
7. When one container closes while another stays open (window and Stage, two windows), who tears
   down what they share (Systems, registries, threads, audio), and in what order?

**Red flags:** `remember` missing around an SDK object; `subscribe`/`register*` with the result
dropped; `destroy`/`close` only on the happy path; a cache with no bound; a resource created in a
handler. Do not infer release from hiding, disabling or parent destruction: check whether the matching
API actually transfers or releases ownership. For pooled objects, inspect retained references.
Check app-owned audio, players and timers explicitly; scene pause alone does not prove they stop.

**Severity:** grows across reopen or survives the container → Major; crash after a lifecycle event
reachable in normal use → Major/Blocker; released late but bounded → Minor.

**Look up:** the ownership and release contract for each SDK type the code acquires
("<Type> release / destroy / close", resource-management overview, the type's KDoc). Whether the
SDK releases children with the parent.

## F2 Threads, frame loop and recomposition

**Why here:** UI, scene, worker and callback code can have different execution contexts. Frame
budgets depend on the target refresh rate. A wrong-context access, blocking operation or race can
break the user experience; establish the contract and cost rather than assume a fixed frame rate.

**Ask:**

1. Which thread runs each piece of changed code? Use evidence (annotations, the API doc, a log of
   the thread name), not assumption.
2. Is any thread-bound SDK API called from IO, a callback thread or a worker?
3. Does anything block the main thread or the frame loop (sync loads, `runBlocking`, I/O, locks
   held across frames, heavy work in `update`)?
4. Is shared mutable state written from more than one thread without atomic update or a single
   owner?
5. Do coroutines respect structured concurrency (cancelled with their owner, exceptions surfaced,
   `CancellationException` rethrown, not swallowed by a broad catch)?
6. Compose: are effects keyed on what they capture (`remember`, `LaunchedEffect`, `pointerInput`
   keys), so a gesture handler does not act on stale state? Are side effects kept out of the
   composable body? Does per-frame data (poses, time) drive recomposition, or is a scene update
   callback being used as the app's frame loop and writing Compose state?

**Red flags:** a restartable worker stopped only by a `running` flag, with no join or generation
token (a fast close-and-reopen runs two loops); `Dispatchers.IO` blocks that build entities; `runBlocking`; `value = value.copy()`
read-modify-write; allocation or I/O inside `update`; callbacks from SDK listeners touching UI
state directly.

**Severity:** reachable thread/race failure follows its demonstrated impact. Blocking cost needs
evidence; a theoretical race or expensive-looking expression remains a candidate, not a defect.

**Look up:** the thread annotation and callback thread of each SDK API involved; the documented
load pattern for the asset type. Performance cost is never decided here: shape-only findings and
triangle / texture / draw-call budgets (whose sources disagree) are candidates for
`spatial-app-performance-workflow`.

**Evidence:** distinguish the API's required context (versioned contract) from its actual call
context (complete scheduling path or runtime observation). A thread name alone does not establish
Looper/dispatcher affinity, and an annotation alone does not prove where a caller runs.

## F3 State ownership and layering

**Why here:** a Spatial app has several parallel views of the same state (2D panel, 3D scene,
gesture handlers, accessibility actions, debug commands, sometimes a second container). When each
keeps its own copy, they drift, and the bug only shows in the second container or after a resize.

**Ask:**

1. For each piece of visible state, who is the single owner? Do the others read from it and send
   intents to it, or write their own copy?
2. Does dependency flow one way: UI and scene → state/logic → data? Does logic import Compose or
   SDK scene types it does not need?
3. Is behaviour-deciding logic (rules, math, parsing, state transitions) separated from SDK and UI
   code, so it can be reasoned about and tested without a device?
4. Do the gesture, accessibility and debug paths call the same function, or duplicate it?
   (Whether they exist and keep their ids is F6.)
5. Is each file doing one job? A file that mixes container declaration, scene building, input and
   business rules is a change hazard, not just a style issue.
6. Do the project's own architecture conventions hold for the change? They override the defaults
   here.
7. Is there code, naming or comments left from a template, a port or an earlier project that this
   app never reaches (dead branches, cue or command names nothing emits, foreign comments)?
   Maintainers tune it and keep it in sync for nothing.

**Red flags:** a `var` in a composable mirrored into an entity by hand; the same rule implemented
twice; ViewModel holding entities; scene code reaching into UI state holders; a 1,000-line screen
file.

**Severity:** two owners that already disagree in a reachable state → Major; duplicated logic that
will drift → Minor; layering that only hurts future change → Minor (audit), omit in a change review
unless the change makes it worse.

**Look up:** nothing SDK-specific usually; the project's architecture doc and conventions first.

## F4 Hard-coding, units and configuration

**Why here:** Spatial values are physical (metres, degrees, seconds, dp at a distance) and depend
on the container size, the space (Shared vs Full), the device and the SDK version. A literal that
looks fine in one window size is wrong after a resize, in Full Space, or on another device.

**Ask:**

1. Are values that are tuned together or shared across files (sizes, distances, durations,
   thresholds, budgets) named once, with units, near their owner?
2. Is geometry that depends on the container computed from the measured size, or fixed for one
   window size?
3. Are user-visible strings in resources, and UI colours, sizes and type from the theme or design
   tokens rather than literals? (Scene and vertex colours are content and may live in code.)
4. Are device, SDK-version, file-path, URL, id or key assumptions hard-coded where they should be
   read, configured or injected?
5. Are units and spaces explicit where values cross a boundary: px vs dp vs metres, window vs
   scene vs Stage space, Y-up vs Y-down, degrees vs radians? A factor such as `/100` or `* 0.001f` can be a valid unit conversion;
   verify units and conditions before proposing a converter or reporting a defect.

**Red flags:** repeated magic numbers in transforms; `Color(0xFF…)` in composables; `Text("…")`;
`if (version == …)`; absolute paths; hand-written unit conversions.

**Severity:** value that breaks a reachable state
(resize, Full Space, another device) → Major; scattered tuned values → Minor; one-off local layout
literal → not a finding.

**Look up:** the platform's size and placement guidance and the design-system tokens, from their
owning skills, only when a concrete value is in question.

## F5 Errors, results and observability

**Why here:** many Spatial calls are asynchronous or policy-gated (open a Stage, request a
permission, start tracking, load a bundle). A dropped result fails silently in a headset where the
user has no console and no obvious way back.

**Ask:**

1. Is every result that can fail (open, load, permission, start) handled on each branch, with
   user-visible feedback where the user expects something to happen?
2. Are exceptions caught at a level that can recover, or swallowed? Is `catch (e: Exception) {}`
   hiding a broken path?
3. Can the user always get out (close the Stage, cancel a mode, recover from a failed load)?
4. Are logs useful (tag, state, ids) and quiet in the hot path and in release?

**Severity:** user stuck or misled after a reachable failure → Major; silent failure with an
obvious retry → Minor; log noise → Minor/Nit.

5. Does input have what it needs to arrive at all (for example, the components an entity needs to
   be hit, one recognizer per input modifier)? Look up the delivery prerequisites for the input API used;
   do not infer the required components or gesture lifetime from this example.

**Look up:** the result type and failure modes of each SDK call involved; input prerequisites.

## F6 Testability and reproducibility

**Why here:** much of a Spatial app's behaviour is only visible on a device and a moving scene,
which makes manual checking slow and unreliable. Code that can be tested on the JVM, and states
that can be reproduced on demand, are what keep later changes safe.

**Ask:**

1. Does the logic that decides behaviour have JVM tests, and do the tests assert behaviour rather
   than run code?
2. Can an important state (a mode, a level, a failed load, time-driven content at time t) be
   reached deterministically, for tests, screenshots or a reviewer?
3. Does randomness or time come from an injectable source?
4. Do automation ids (test tags, semantics, accessibility actions) exist on what tests drive, and
   does the change keep them?

**Severity:** absent tests or a driver are coverage gaps, not demonstrated runtime defects.
Explain the important untested behaviour and a useful regression. They block acceptance only
when a relevant project/delivery contract requires that missing evidence.

## F7 Platform contracts, security and release safety

**Why here:** some mistakes do not show in development but fail at launch, in review by the store,
or on another device: entry and container declarations, permissions, experimental APIs, exported
components, phone + XR guards, comfort in Full Space.

**Ask:**

1. Do declarations and permissions match the SDK line's contract (entry, containers, manifest,
   runtime permissions)? Run the owning checks and look the contract up; do not recall it.
2. Security and privacy: are secrets in source? Is anything experimental, debug-only or exported
   reachable in a release build? Do tracking, camera, hand or eye data, or user content end up in
   logs, files or analytics? Does a denied permission (including "don't ask again") leave a working
   path?
3. Do 2D SpatialUI surfaces pass the design-system gate, and does the accessibility audit pass?
4. In Full Space: can the user always leave, and does motion respect the selected experience
   and comfort requirements? Moving scene content is not automatically unsafe camera motion.

**Severity:** establish the actual release artifact, access controls and reachable impact before
calling an exposure or policy violation. Intentional fallback to 2D is not itself a defect.
Warnings and source patterns require triage; they do not set severity automatically.

**Look up:** entry and container declaration rules, permission and experimental-API rules for the
project's SDK line; run the owning skills' scripts (`automation.md`).
