# Models beside a window

Use this reference when a user wants a model beside a Planar window or reports
3D content disappearing at its edges. Preserve the requested spatial relationship:
“beside the window” and “inside the page beside its text” describe different results.

## Choose the region from the intended result

| Intended result                                                | Recommended shape                                                                                         | Boundary and tradeoff                                                                                                                                                      |
| -------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| A preview beside text inside the existing page                 | Keep Planar; use a Row with a dedicated SpatialView region                                                | The model remains inside the window and its default depth. This changes an outside-the-window request into an embedded preview, so describe that choice explicitly.        |
| A separate model window beside the main window in Shared Space | Declare a Volumetric WindowContainer; request initial relative placement through the public SpatialUI DSL | A separate lifecycle and configured width/height/depth; all model content still needs to fit. Initial placement is subject to target ROM behavior and later user movement. |
| A model placed in a room or at a world-space location          | Stage with an app-owned Entity hierarchy                                                                  | Stage enters Full Space and hides other applications' windows. Select it for the environmental relationship; do not silently change a Shared Space task.                   |

Planar uses the system default depth. Volume lets the app configure depth; it does
not remove width, height, or depth clipping. Increasing an Entity's local X or
adding Compose offsets cannot escape its containing WindowContainer.

## Embedded preview layout

Inside the existing WindowContainer content, reserve a real layout region:

```kotlin
Row(Modifier.fillMaxSize()) {
    Column(Modifier.weight(1f).fillMaxHeight()) {
        // Existing Hello PICO page and controls, using PicoTheme/SpatialUI.
    }
    SpatialView(
        modifier = Modifier.weight(1f).fillMaxHeight(),
        initial = { content, _ ->
            // Load the existing bundle/scene once and attach its root here.
            content.addEntity(previewSceneRoot)
        },
    )
}
```

`previewSceneRoot` stands for the root loaded from the existing authored assets,
not a new primitive-generation API. Use [Resources Loading](resources-loading.md)
for `AssetBundle.load` and the delivered `runtimeSceneKey`; preserve the bundle and
manifest instead of recreating assets. The snippet shows layout and attachment,
not complete resource ownership. The app must destroy its owned Entities and
close its bundle when that preview is disposed; do not reattach them from `update`.

Fit the loaded root to the actual view/window intersection, allowing room for
rotation or scaling. When implementing measurement and fitting, use the
`spatial-sdk-scene-builder` reference
[SpatialView and WindowContainer Bounds](../../spatial-sdk-scene-builder/references/spatialview-windowcontainer-bounds.md).
The preview region can be smaller than the window. Do not infer clipping bounds
from display density or assume that the model's pivot is its geometric center.

## Separate Volume window with initial relative placement

The following is the public SpatialUI 6.2.8 DSL shape, inside the app's existing
`SpatialAppScope`. Import `Form`, `WindowContainer`, `WindowContainerSize`, and
`Placement` from `com.pico.spatial.ui.foundation.dsl`, and Compose `dp`.

```kotlin
WindowContainer(
    id = "cube-preview",
    form = Form.Volumetric,
    defaultSize = WindowContainerSize(
        width = 600.dp, height = 600.dp, depth = 400.dp,
    ),
    placement = {
        val main = containers.firstOrNull { it.id == "Main" }
        if (main != null) Placement.right(main, offset = 24.dp)
        else Placement.none()
    },
) {
    // SpatialView content uses the same load/attach/fit/dispose path as above.
}
```

Replace `Main` with the existing main window's declared ID. Open the declared
`cube-preview` through the app's `SpatialNavigator.openWindowContainer` after the
main window is open. For multiple main-window instances, select the intended
instance using its actual tag rather than taking the first matching ID.

The example dimensions are presentation choices in dp, not measured model size
or guaranteed defaults. `placement` requests where the new window starts relative
to an existing container when it is created. It does not establish continuous
following, a fixed world pose, or a guarantee that the system honors the request
on every ROM. Do not use restricted core `PlacementConfiguration` directly.
If the selected SDK lacks this public DSL, explain that version gap and verify
its supported placement path instead of claiming all windows have system-only
positioning.

## Verification

Check the project BOM and the corresponding public API before copying a template.
Build and inspect the packaged bundle/scene key, then verify on the target ROM:
the model fits while rotated, window resizing stays visible, reopening does not
duplicate Entities, and closing the preview releases its resources. For a separate
window, record the initial placement actually observed and later movement behavior.
Source and simulator evidence remain separate from physical-device acceptance.
