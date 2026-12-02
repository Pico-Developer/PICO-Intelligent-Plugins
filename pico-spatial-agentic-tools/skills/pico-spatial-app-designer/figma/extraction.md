# Extract Figma design facts

## Read the source

Fetch the requested file/node with an available Figma source tool. With `d2c_get_figma_data`, retain the returned XML and preview directory while reading. Record the actual URL/node and the available frame/state scope in the extraction notes. Inspect parent/child structure, Auto Layout, constraints, nested component insets and bounding boxes alongside the preview.

Extract facts relevant to the task:

- App-owned surfaces and dimensions, with units and any scale assumptions.
- Page/region hierarchy, navigation, repeated items and shared component instances.
- Arrangement, alignment references, widths/heights, gaps, padding ownership, clipping and scrolling when evidenced.
- Component identity and variant, caller-owned content and visible selected/disabled/open states.
- Typography roles, color/token annotations, custom colors, opacity and radii.
- Images, icons, thumbnails and other assets, including the source node and original reference.
- Visible overlays, attached navigation/tools, companion surfaces and spatial content.
- Explicit interaction/prototype information supplied by the tool. Static appearance alone does not prove navigation, persistence, network behavior or an unseen state.

Separate app content from room/passthrough backgrounds, browser frames, system UI and presentation scenery. Derive an app surface's dimensions from its own bounds, not the entire preview image.

## Preserve assets

`<Icon download-url>` and `<Image src>` identify source artwork. Use `d2c_download_icons` when the tool exposes that export path, or download/export the actual referenced asset with the available source tool. Keep original files and formats when available; do not replace them with initials, emoji, approximate icons or a gradient.

When the task requires an icon that the source does not supply, use the [current icon guide](../design/design-reference/assets/icons/README.md), searching existing resources before drawing. Do not replace an available source icon just to use the catalog.

Save task resources in a durable local task location and keep their references usable. A temporary tool directory is not a durable resource delivery. Preserve the source identifier and distinguish missing assets from placeholders already present in the original design.

## Keep facts and uncertainty separate

Use XML/annotation values where available and the preview to understand their composition. Mark measurements inferred only from an image as estimates, including scale uncertainty; screenshot pixels do not establish native dp automatically. Record conflicts between the source, supplementary requirements and existing design rather than silently discarding one.

The user's requested change determines whether to preserve or revise a design fact. Keep new decisions distinguishable from extracted facts. Do not invent unseen pages, callbacks or states and attribute them to Figma. Further design can use the existing design method and knowledge.
