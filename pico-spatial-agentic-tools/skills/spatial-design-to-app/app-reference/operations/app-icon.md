# Connect application launcher artwork

Apply this material when implementing the launcher identity for a new application or an explicit replacement, including delivered **application launcher icon** assets. For unrelated changes to an established application, preserve its existing launcher configuration. A scaffold's default icon is a temporary baseline, not evidence that a new application's identity is complete. If required artwork is missing, report the design gap and obtain it through the current design/dev process; do not silently accept the template icon as the final result. Read-only knowledge queries require no artwork production.

Page icons still use [resource loading](../common/resource-loading.md); `Icon` and `Modifier.spatialHoverEffect` do not configure the desktop icon.

Read the delivered image purposes and background-to-foreground order. Resolve the actual layer paths from the functional notes and resource delivery. Use the original layers, keeping the accepted design package unchanged. Preserve their embedded Display P3 color information and static material shading; do not relabel profiles, recolor the artwork or flatten the layers during restoration. SDFs and Android configuration are implementation outputs in the app module.

## Generate the engineering resources

When adding or replacing a launcher icon from layered PNGs, use `pico-cli project icon create` as described in `pico-project-icon`. Pass the Gradle project root, the application module and one `--image` per 1024 × 1024 layer, in background-to-foreground order. The command writes the layers, generates a signed distance field (SDF) for each layer and a flat launcher icon, and updates the module's resource XML and Android Manifest.

```bash
pico-cli project icon create --dir "/path/to/project" --target-module :app --image "/path/to/background.png" --image "/path/to/foreground.png" --format json
```

Replace the example `:app` with your actual application module. A flat launcher icon cannot replace the per-layer SDFs.

If the resources are already complete, skip generation and verify the configuration below. If the installed pico-cli lacks this command, use Android Studio's [App Identity Configurator](https://developer-cn.picoxr.com/document/spatial-toolkit/manage-app-icon/) or a standalone `primer-cli icon create --method local` when available.

Use local generation for already separated artwork. Re-running AI Split during restoration can change the accepted layers. The desktop owns their hover movement, highlights and shadows; no Compose animation is required for this integration.

## Android resource configuration

The following example uses Primer's generated naming. Equivalent names are fine when references match. Files belong to the selected application module:

```text
src/main/res/drawable/icon_3d_layer_0.png   background
src/main/res/drawable/icon_3d_layer_1.png   foreground
src/main/res/drawable/icon_3d_sdf_0.png     background SDF
src/main/res/drawable/icon_3d_sdf_1.png     foreground SDF
src/main/res/mipmap-xxxhdpi/ic_spatial_launcher.png
src/main/res/values/drawables_3d.xml
```

Keep PNG bytes and names consistent. When replacing older resources, remove only obsolete files for the same generated resource name (for example an old `icon_3d_sdf_0.webp` alongside its replacement PNG), to avoid duplicate Android resource definitions.

`drawables_3d.xml` lists **foreground-to-background**, the reverse of the tool's input order. Both arrays must use the same order and pair each layer with its own SDF:

```xml
<resources>
    <array name="icon_3d_list">
        <item>@drawable/icon_3d_layer_1</item>
        <item>@drawable/icon_3d_layer_0</item>
    </array>
    <array name="icon_sdf_list">
        <item>@drawable/icon_3d_sdf_1</item>
        <item>@drawable/icon_3d_sdf_0</item>
    </array>
</resources>
```

For three layers, add `layer_2` and `sdf_2` first in their respective arrays. Merge the following into the existing `<application>` in `src/main/AndroidManifest.xml`, retaining its other attributes, activities and spatial-container metadata:

```xml
<application
    android:icon="@mipmap/ic_spatial_launcher"
    android:roundIcon="@mipmap/ic_spatial_launcher">
    <meta-data
        android:name="icon.3d.list"
        android:resource="@array/icon_3d_list" />
    <meta-data
        android:name="icon.sdf.list"
        android:resource="@array/icon_sdf_list" />
</application>
```

The Manifest already declares the Android namespace on its root. Update existing entries rather than duplicating them. The ordinary icon is the flat composite; the two metadata entries supply layered resources to supported PICO desktops.

## Verify the integration

In a managed Dev Run, Builder checks resource/Manifest integration during implementation, and Critic owns desktop appearance acceptance below. Builder does not need a separate launcher visual review before candidate handoff. Standalone integration retains the applicable verification.

For a new application or launcher replacement, confirm that the built application contains the delivered layers and generated SDFs, that resource arrays pair them in the documented order, and that Manifest references resolve to those resources and the compatibility composite. Inspect the installed application's desktop icon when launcher appearance is part of the acceptance claim; an in-app screenshot does not show it. Report unavailable desktop observation or generation capability separately from completed source/resource work. Missing required artwork or resources remains an outstanding delivery item; unrelated changes to an established app do not require replacing or revalidating its launcher.
