# Choose and Continue 3D Execution

## Choose the path

1. Identify the requested result, what must stay unchanged, and how completion
   will be demonstrated. Select App, Kotlin scene, or Editor authoring guidance
   by the work it owns. Loading a Skill or using a 3D capability does not start a
   Run. Keep work on the same target inside its active managed Run when that Run
   owns the write.
2. Honor explicit execution preferences. A request to use the Editor workflow selects it
   even for a small task; explicit direct execution or a request not to use Editor
   overrides the Editor default. Continue Run-owned writes through the current Handoff.
3. For Editor work without an explicit execution preference, use the workflow for complete
   scene creation from scratch or an overall scene rebuild, including complete environment
   delegation from an app Agent. The task owns overall composition, layout and a verified
   visual result, normally coordinating assets, structure, placement, materials/effects and
   scene review. Not every stage or packaging is required. Existing designs and primitive-only
   construction still qualify; no literal "workflow" wording is needed.
   Judge the whole requested deliverable before setup, not just its first small step.
   `spatial-editor-workflow` delivers a packaged scene (`.bundle`, `.scenes.json`, and
   `.handoff.md`), not a runnable Spatial SDK app or APK; when a short or one-sentence prompt
   is ambiguous between a scene package and a runnable app, clarify deliverable scope before
   starting a scene-only Run (or route runnable Stage app delivery through
   `spatial-app-dev-workflow`).
   For this path, verify workflow registration and start the Run before standalone Editor
   provisioning; workflow initialize owns setup. `ensure_editor_ready` does not start a Run.
   Scoped edits and single-asset operations default to direct execution, including batches,
   async operations and iterative fixes. An empty scene, object count or App delegation alone
   does not select a Run. Inspect the target when the scope is unclear.
   For code-owned work, start a managed 3D Run when explicitly requested, when the deliverable needs
   formal Run evidence, or when a required dependency, handoff, or recovery
   property cannot reliably be satisfied directly and the Run supplies it. Name
   that concrete requirement. When facts are missing, inspect the target before
   choosing. Do not use a Run to resolve an unclear scope or missing capability.

## Editor AIGC availability

Before using or delegating Editor AIGC, check `data.region` in `pico-cli tool list --format json`.
In `us`, do not use Editor AIGC with any provider, even if MCP advertises the tools or suggests
them as a fallback. Skip `generate_3d_model`, `generate_3d_scene`, `generate_texture_asset`,
`open_ai3d_settings` and related login, polling and retry steps. Apply this limit to direct work,
managed Runs and recovery. If generation is required, explain the limitation and request the
missing asset. Importing existing files, scene editing, material binding and packaging remain available.

## Direct Editor operations

For direct Editor work, use the intended connected session. If it is not ready,
use `ensure_editor_ready` for the target project, then use its documented native
Editor tools. Verify the saved scene or requested output. In a managed Editor
Run, use its current tools and Handoffs instead of starting a direct session.

For direct material work, use the native PBR, Cloth, Unlit or supported Shader
Graph tools. Custom GLSL and FreedomMat source authoring and FreedomMat-backed
builtin templates are unavailable. Treat requests requiring those routes as
unsupported. Older Editor docs may still describe source compilation, preview,
template selection or script calls for these routes. Leave those routes unused,
including for an explicitly supplied source file.

For direct entity component operations such as attaching, inspecting, editing, or
removing a custom component, use the tools advertised by the connected Editor
after readiness. If the needed tool is absent, report which operation is unavailable.
Kotlin component declaration sync does not change the entity.

For supported direct Editor model generation, retain the task ID returned by generation
and use `poll_generation_status` to check that task. If no task ID was returned,
report that the submission could not be confirmed.
`update_generation_progress` only changes the Editor display; its success does not
confirm submission, generation, or import. Verify the imported asset separately.

## Reuse the methods

Both paths can use the relevant authoring, asset reuse, spatial constraint,
verification and repair guidance. Apply it to the requested scope. When direct
results fall short, use the relevant method and verify the repair before
considering a different execution path. SceneSpec submission, Handoffs, approval
steps, and Run receipts apply only inside the managed path. Direct work may plan
without creating those artifacts.

## Continue after a Run fails

Use the live Run state. Waiting, uncertain submission, and recoverable failure
stay with the current Run and its published recovery actions. When that path
cannot continue, confirm its writer and conflicting in-flight work have stopped
before writing to the same target. Terminal status alone does not confirm cleanup.

Within the original authorization, inspect the actual project, accepted artifacts,
and known task outcomes. Continue directly using the available atomic tools for
only the remaining work. Reuse completed results and observe existing async tasks;
do not repeat completed operations or resubmit an uncertain generation or write.
Keep the original Run record. If ownership or a required capability is unresolved,
report the specific blocker rather than bypassing it.

## Verify the actual result

Keep the user's acceptance criteria across both paths. Direct work provides its
own build, saved scene, runtime checks, or verified outputs as applicable. A
managed delivery provides the evidence required by its Run contract. When visual
screenshots serve as formal review or acceptance evidence in Spatial Editor, always
request `get_viewport_screenshot` with `capture_mode="offscreen"`, explicit integer
`width` and `height` (such as `1280x720` or `1024x1024`), and explicit camera pose or
framing so the capture has fixed dimensions without GUI selection gizmos, orientation
axes or light icons, keeping the raw output image file unmodified; window-sized
`capture_mode="viewport"` (or GUI `"auto"` window capture with overlays) is strictly
for interactive debugging and never qualifies as formal pass proof. If direct
continuation completes work after failure, report the old Run outcome separately
from the verified task result and call out any missing required managed evidence.
Do not create a Run just to validate direct work.
