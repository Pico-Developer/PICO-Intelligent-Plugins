# Depth and transforms

Use declared spatial dimensions and transforms only. Imports: foundation.layout for depth/depthIn/Box3D/padding3D/alignDepth/zOffset; foundation.effect3d for rotate3D/scale3D; foundation.geometry for Rotation3D/Scale3D/DpOffset3D. The complete example in [Examples.kt](Examples.kt) shows a declared depth and z offset.

Depth participates in measurement; zOffset changes placement, not container bounds. Modifier order changes measurement and drawing, so preserve the verified chain of the specific API rather than assuming every spatial modifier can be reordered. A Volume container's depth is not restored by putting depth on one child.

View/Compose pixel coordinates and right-handed scene meters are distinct. Use PhysicalLengthConverter/LocalPhysicalLengthConverter for physical length conversion when crossing those spaces; world scale can affect the physical result. Preserve the full position/rotation/scale and owning frame, not just a screen X/Y offset. Read the AttachmentPanel page for entity parenting: parenting to a rotating object also rotates the panel, while a stationary sibling does not.

## Depth measurement and placement

[DepthLayoutExamples.kt](DepthLayoutExamples.kt) adds constrained `depthIn`, exact
`requiredDepth`, `Box3D`, `padding3D`, `alignDepth` and a custom `layout3D` modifier.
`depthIn` respects incoming depth constraints; `requiredDepth` requests its own depth.
Use a spatial ancestor that supplies 3D constraints. `Box3D` lays children along depth;
`DepthAlignment.DepthFront`, `DepthCenter` and `DepthBack` align them within available depth.
The custom layout preserves the child's measured width, height and depth and places it
at the local origin; it does not convert scene meters into layout pixels.

## Z offset and transform parameters

`Modifier.offset(z = 10.dp)` uses `com.pico.spatial.ui.foundation.layout.offset`.
It is the static layout Z offset. `Modifier.zOffset { ... }` reads a pixel-valued
lambda during placement; state-driven values can change Z over time. Convert dp with
the lambda's density scope when needed, for example `zOffset { 10.dp.toPx() }`.
Both change placement without reserving additional measured depth.

These layout modifiers are distinct from the `offset` inside `spatialHoverEffect {}`:
that hover scope accepts XY only. Keeping layout Z support does not add a Z-hover
operation. See [hover](hover.md) for the supported hover DSL.

`rotate3D(degree, axis, pivot)` takes degrees, a `RotationAxis3D` and a normalized
`NormalizedPoint3D` pivot. Its lambda overload returns `Rotation3D`.
`scale3D` accepts a uniform factor or separate X/Y/Z factors with a normalized pivot;
its lambda overload returns `Scale3D`. A gesture's `centroid` is a normalized pivot,
not a pixel or meter translation. Choose the intended pivot explicitly when needed;
existing `RotateTarget`/`ScaleTarget` in [Examples.kt](Examples.kt) use the default pivot.
The same file's `TransformTarget` shows the combined recognizer, without duplicating
those individual gesture examples.
