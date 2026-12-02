# Planar window implementation

Use this material when the design or existing app calls for a planar window. Use the generated Application → launch(::mainApp) → DefaultWindowContainer → PicoTheme entry and preserve existing working registration. Do not hand-author another project foundation.

For the primary launch window, restore the declared first-open size in launcher Activity metadata:

```xml
<meta-data android:name="pico.spatial.windowcontainer.defaultsize" android:value="720x540" />
<meta-data android:name="pico.spatial.windowcontainer.defaultsize.unit" android:value="dp" />
<meta-data android:name="pico.spatial.windowcontainer.materialbackground" android:value="1" />
<meta-data android:name="pico.spatial.windowcontainer.resizetype" android:value="2" />
```

720x540 illustrates an accepted size, not an app default. Preserve the scaffold's planar style. Read the default size from Preview and resize requirements from the existing design notes, including `data-design-note`. Apply explicit design values; preserve existing window behavior for unspecified properties. Resolve a missing value only when it prevents implementing a requested resize behavior. `ContentSize` (metadata 2) supports both Min and Max; `ContentMinSize` (1) cannot establish Max. Default is still launcher metadata.

Attach constraints to the direct content root within the container scope, using the accepted dp bounds. `windowConstraints` is a scope member extension and needs no import. The following bounds illustrate a design; substitute the actual accepted values:

```kotlin
DefaultWindowContainer {
    PicoTheme {
        Box(modifier = Modifier.windowConstraints(
            minWidth = 640.dp, minHeight = 480.dp,
            maxWidth = 1200.dp, maxHeight = 900.dp,
        )) {
            PlayerContent()
        }
    }
}
```

For an explicit container use `WindowContainer(id = "main", resizeType = ContainerResizeType.ContentSize)` with the accepted constraints on its actual content root. Values may come from application variables or helpers; no fixed source marker or literal-only syntax is required. Ensure that the constraints affect the window rather than an unrelated nested element, and that another sizing modifier does not override them.

Map the resize mode from the design note to `pico.spatial.windowcontainer.resizerestriction`: free=0 (`NonUniformResizable`), locked=1 (`UniformResizable`). Disabled resizing uses equal Min/Default/Max bounds. Map viewing-distance scale independently to `pico.spatial.windowcontainer.worldscaletype`: dynamic=1 (`WorldScale.Dynamic`), fixed=2 (`WorldScale.Fixed`); 0 is Automatic. For explicit containers use `defaultResizeRestriction` and `worldScale` with those SDK enums.

Implement the note's content adaptation through available-space layout, media fitting, reflow or intentional scrolling. The default-size Preview does not demonstrate resize behavior; a note records an implementation requirement. Follow the existing [verification responsibilities](../operations/verification.md) for the actual task, without a separate sizing evidence file or mandatory resize launch gate.

Read the window-background decision from the existing design materials. Keep primary window material for the usual glass surface, including an authored translucent content tint. Disable the backing when the design explicitly requires transparency, an opaque full-root replacement, or a different local material. Use materialbackground=0 in launcher metadata for the primary launch window, or enableMaterialBackground=false in the properties of an explicit WindowContainer DSL. For a local replacement material, configure its shape and clipping on the content that owns it; do not stack it over the original backing. Do not copy browser gray fallback, shadow or outline into content. This primary-shell setting does not reconfigure Subwindow or an AttachmentPanel.

Preserve additional surface ownership, independent lifecycle and placement from the design. Subwindow is an attached surface, not a second copy inside the main body. TabBar/Toolbar/Augment are window attachments even when their declaration nests in a page. Never add avoidance padding to pretend they occupy page space.

## Open and close registered windows

Read `LocalSpatialNavigator.current` from
`com.pico.spatial.ui.platform.containers` in composition. Invoke navigation from the
accepted user action, using an existing registered container ID:

```kotlin
val navigator = LocalSpatialNavigator.current
val openDetail = {
    navigator.openWindowContainer(
        "DetailWindow", tag = "selected-item",
        bundle = android.os.Bundle().apply { putString("id", itemId) },
    )
}
val closeDetail = { navigator.closeWindowContainer("DetailWindow", tag = "selected-item") }
```

Here `itemId` comes from application state. The tag identifies the window instance;
use the same ID/tag to close it. `closeWindowContainer()` closes the current container.
This API manages window containers, not ordinary in-page navigation or business state.
