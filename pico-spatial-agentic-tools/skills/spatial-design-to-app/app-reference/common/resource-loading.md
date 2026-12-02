# Package and load accepted resources

Package the actual resource selected by the design or supplied by the user. Resolve the path from the region dependency records, Preview resource declaration or supplied export. Each use restores its own dimensions, fit/crop, alignment, clipping, visibility and data binding. The same cover can appear at different sizes without generating a second artwork file.

Restore design-specified image corner clipping as well as the resource and size. The Preview image's `border-radius` must reach the native image display through `Modifier.clip(RoundedCornerShape(...))`. For example, a 96dp application identity image with a declared 24dp radius needs both sizing and clipping; loading the correct square PNG alone leaves square corners. [ResourceExamples.kt](ResourceExamples.kt) shows this complete example; its dimensions and radius belong to that example's design.

| Accepted source                        | Packaging and loading                                                               |
| -------------------------------------- | ----------------------------------------------------------------------------------- |
| Android drawable/vector XML            | preserve the drawable and use painterResource                                       |
| PNG/JPEG/WebP or other bitmap          | preserve the original; use existing painterResource or the app image loader         |
| SVG illustration/cover                 | package under app/src/main/assets; load its asset URI through Coil with SVG support |
| SVG monochrome icon                    | load a Painter with the same SVG-capable loader and pass it to SpatialUI Icon       |
| SDK icon or explicit catalog reference | resolve that exact ID/file; keep its native loading path                            |
| authored model / bundle / scene        | Editor delivery and scene loading; never the Preview placeholder SVG                |

See [Delivered artwork left unused](restoration-counterexamples.md#delivered-artwork-left-unused) before connecting resource slots.

## From Preview artwork to native slots

Inspect the resource record together with Preview's `leading-icon`, `trailing-icon`, standalone `sui-icon` (`name` or `src`), image sources and references selected by state/data bindings. Include relevant hidden/expanded states. Read the corresponding component guidance to distinguish application artwork from component-internal glyphs.

For a catalog name, use the Designer's [Icon guide](../../../pico-spatial-app-designer/design/design-reference/assets/icons/README.md) to trace the alias to its stable catalog ID and exact SVG. Use the delivered project-local file and its recorded use; a Preview alias is not automatically an Android drawable or SDK icon. If standalone delivery is missing, report the gap and recover the exact original from the catalog when available, recording the resulting project file in the existing resource record. Otherwise request the missing artwork through the current handoff. Do not copy the whole Preview runtime/catalog, silently skip the icon, or select a similar replacement.

Package that file using the loading paths below, then pass its Painter/artwork to the intended slot:

| Preview use                              | Native connection                                                                |
| ---------------------------------------- | -------------------------------------------------------------------------------- |
| SideNavigationItem leading/trailing icon | `leading` / `trailing` lambdas containing the accepted artwork                   |
| ListItem leading/trailing icon           | `leadingContent` / `trailingContent` lambdas containing the accepted artwork     |
| Standalone Icon or image                 | Corresponding native Icon/image with accepted size, tint or full-color rendering |

The [SideNavigation examples](../components/SideNavigation/Examples.kt) and [ListItem examples](../components/ListItem/Examples.kt) show Painter-based icon slots. Apply the design's actual dimensions, state tint and visibility. Text-only examples teach the same component API; they do not remove icon/image requirements from the design. Check the loaded result in the running app, including load failures and relevant state changes.

## SVG loader

Use `io.coil-kt:coil-compose:2.7.0` and `io.coil-kt:coil-svg:2.7.0` together. [ResourceExamples.kt](ResourceExamples.kt) contains complete loader, artwork and monochrome Icon functions. Create one shared ImageLoader in the app's loader owner. Its SvgDecoder handles packaged SVG files; use the same loader at each call site.

Pass the actual packaged asset path and accepted description. Supply the declared sizing/clipping Modifier and ContentScale.Crop for a declared cover crop; leave Fit only when that matches the accepted fit. The icon example omits tint when none was declared, so the component owns its state foreground. An explicit acceptedTint changes only that call.

Tint means coloring a monochrome symbol. Preserve full-color image/SVG artwork without Icon tint. For an icon with no declared tint, inherit the component's content color. Restore cover fit as ContentScale.Crop, centered crop and accepted bounds when specified; do not stretch by default.

Preserve SVG illustrations, covers and other image artwork without unnecessary format conversion. Do not replace originals with thumbnails, redraw similar artwork, select another icon or substitute an emoji. Trace each asset ID through packaged file and actual loading call during review. A clean compilation does not establish resource rendering. Report missing delivery/loading requirements and how this run resolved them.

## UI icon selection and format adaptation

For a missing or newly requested UI icon, use the Designer's [current icon guide](../../../pico-spatial-app-designer/design/design-reference/assets/icons/README.md): reuse supplied Figma/app artwork, search the existing catalog, then draw only when no suitable resource exists or a new icon is explicitly requested. Use that guide's search, preview and stable IDs; there is no separate Figma icon catalog.

Package the selected actual file. Existing Android vectors use painterResource. Supplied SVG icons can use the SVG loader above. For newly drawn icons, follow the same guide's [native delivery instructions](../../../pico-spatial-app-designer/design/design-reference/assets/icons/drawing.md). When a native vector is required, preserve geometry, dimensions and transparent cutouts; conversion is format adaptation, not a new icon selection or redraw. Keep the approved SVG source. Do not rasterize UI icons merely to avoid their vector details.
