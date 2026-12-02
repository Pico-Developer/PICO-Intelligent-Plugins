# Volume container implementation

Restore the accepted width/height/depth and unit on the actual WindowContainer.
For the generated default window, keep `DefaultWindowContainer` and configure the
launcher Activity in `AndroidManifest.xml`:

```xml
<meta-data android:name="pico.spatial.windowcontainer.style" android:value="2" />
<meta-data android:name="pico.spatial.windowcontainer.defaultsize" android:value="900x600x400" />
<meta-data android:name="pico.spatial.windowcontainer.defaultsize.unit" android:value="dp" />
```

Replace the example dimensions with the accepted values. Review the actual launcher Activity and compare the form, all three dimensions and unit. For a separately owned explicit container, set the size on the actual WindowContainer:

```kotlin
WindowContainer(
    form = Form.Volumetric,
    defaultSize = WindowContainerSize(width = 900.dp, height = 600.dp, depth = 400.dp),
) { /* accepted scene content */ }
```

Imports: com.pico.spatial.ui.foundation.dsl.WindowContainer, Form, WindowContainerSize and androidx.compose.ui.unit.dp. Use this extract inside the existing SpatialAppScope entry. Verify explicit, computed or converted values at the owning container.

Use the generated volumetric registration and keep spatial content within the accepted scene. Do not reproduce Preview wireframes/background labels. Volume dimensions are distinct from entity transforms in meters: no fixed dp-to-meter ratio. Preserve explicit meter units using SDK unit conversion/size support rather than changing the design units. Window attachments and entity attachments have different owners; read the relevant component page. Follow model/behavior/resource notes, not only the Web front-view drawing.
