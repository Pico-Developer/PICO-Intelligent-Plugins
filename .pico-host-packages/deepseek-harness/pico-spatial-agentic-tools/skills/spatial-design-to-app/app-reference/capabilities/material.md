# Material and color effects

A system window shell and a local material-backed AttachmentPanel have different ownership. Preserve window shell settings through the relevant container/component. Do not wrap Subwindow/dialog/Menu/Sheet content in a second glass shell. Native window materials are com.pico.spatial.ui.platform.Material, not an invented WindowMaterials API.

For an AttachmentPanel, add content-root backgroundMaterial only when the design requests a material backing (`surface-material="regular"` on the Preview content root, or legacy host `background="material"`). Use `.backgroundMaterial(enable = true, style = Material.Regular)`. Prepend `.clip(acceptedShape)` when the design specifies clipping. An omitted/transparent choice stays transparent. See [AttachmentPanel](../components/AttachmentPanel/README.md).

For accepted vibrant customization, imports are foundation.vibrant.Vibrant, foundation.vibrant.withVibrant, graphics.Vibrant (Color extension), and foundation.vibrant.vibrantEffect. Prefer existing component/PicoTheme values. A browser RGBA fallback is not a request to replace the Native palette or reimplement compositor blending. Preserve explicit app-owned colors separately. Spatial materials and hover may differ in non-Spatial previews; report actual runtime evidence accurately.

For the usual window restoration, retain the system glass and do not add another root material. An explicitly requested change to the window material is a different API use case: consult [window background configuration](../containers/planar.md) for the owning switch and supported configuration. It is not a default design recommendation; preserve the requested effect and configure the owning window through its supported API.

Authored translucent content-root tint, border or artwork is separate from the glass itself.
Restore it through the [surface decoration entry](../common/surface-styling.md), preserving the
chosen backing. Browser differences in blur/environment mixing do not make these app-owned
colors Web-only. Apply component-specific scope for dialogs, companions and attached UI.

For Vibrant inheritance, encoding, animation limits and the platform switch, read
[the existing Vibrant reference](../../../pico-spatial-app-designer/design/design-reference/vibrant.md).
[VibrantExamples.kt](VibrantExamples.kt) provides modifier-based color animation and
same-tier encoded-color animation with caller-supplied colors.
