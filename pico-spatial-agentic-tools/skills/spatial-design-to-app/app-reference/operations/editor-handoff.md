# Deliver pending authored content

A to-create model is an implementation requirement. Follow the [Editor execution choice](../../../spatial-editor/references/3d-execution.md). Use verified direct authoring when it fulfills the design and handoff. For managed execution, verify the `spatial-editor-workflow` package is available and provide the accepted appearance, behavior, ownership, units and resource constraints. The v8 package and Editor drivers establish readiness, so no dynamic backend preflight is required. Follow one structured recovery outcome before considering a degraded path. Do not silently replace authored content with Kotlin primitives or the Web placeholder.

Consume the real .bundle plus .scenes.json pair or supported authored-content result and integrate it. Reuse suitable existing resources; send explicit modification requirements when needed. Preserve the persisted authoring result and user-visible impact of unresolved authoring requirements.

Record the owning Preview region or scene note, real project-relative resource paths and persisted Editor result for pending authored models. Verify that the app loads the files in the intended scene and that the implemented behavior follows the notes. File existence alone does not establish model quality or animation.
