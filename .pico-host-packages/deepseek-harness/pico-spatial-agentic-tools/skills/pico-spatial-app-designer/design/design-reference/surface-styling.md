# Styling application surfaces

When a visual style is supplied, compose the main page, opened dialogs, companion windows and
3D UI panels as a coordinated whole. Choose each surface's tint, opacity, foregrounds, borders,
artwork and interaction states for its role. Use the selected component's documented styling
entry; the warm examples are explicit application choices, not new SDK defaults.

## Main window: declare background ownership

Before composing a new or restyled planar window, record its main-background owner, content root,
page organizers and shell setting in the existing design record or window's `data-design-note`.
Reuse accepted decisions for local edits and keep the same ownership across destinations.

| Main background | Preview | Native restoration |
| --- | --- | --- |
| System glass | Default shell; transparent content root and pages. | Retain the window backing. |
| Glass with translucent decoration | Default shell; tint, border or artwork on the actual content root. | Retain backing and map decoration to the existing `Column`, `Box` or `Row`. |
| Opaque application root | Shell `background="transparent"`; opaque content root covering the window. | Disable primary backing with `materialbackground=0`, or `enableMaterialBackground=false` for an explicit `WindowContainer`. |

The following example retains glass and decorates the existing root; its colors and sizes are
application choices, not SDK defaults. Page padding stays inside that root, and local cards keep
useful fills. All navigation destinations use transparent page organizers.

```html
<sui-planar-window id="calendar-window" style="width:960px;height:640px"
    data-design-note="Main background: glass with #calendar-content decoration; pages transparent; retain native backing.">
  <div id="calendar-content" style="display:flex;flex-direction:column;flex:1;min-height:0;
      background:#f7e3c4d6;border:1px solid #71463166;border-radius:32px;color:#48251b">
    <div id="calendar-page" style="flex:1;min-height:0;padding:32px">
      <sui-text text="Calendar" text-style="titleLarge"></sui-text>
      <div id="date-cell" style="padding:16px;background:#fffaf0;border-radius:16px">
        <sui-text text="Monday · Studio visit" text-style="titleMedium"></sui-text>
      </div>
    </div>
    <div id="calendar-settings" hidden style="flex:1;min-height:0;padding:32px">
      <sui-text text="Settings" text-style="titleLarge"></sui-text>
    </div>
  </div>
</sui-planar-window>
```

Reuse the actual root rather than adding a styling wrapper. Neither `DefaultWindowContainer` nor
`WindowContainer` has a `backgroundColor` or root `modifier` parameter; use the existing
[planar window mapping](../../../spatial-design-to-app/app-reference/containers/planar.md).
Layout-only pages stay transparent without decorative borders or shadows. A second large surface
needs a distinct content or action purpose; preserve explicit user or accepted design requirements.
Removing system glass alone does not remove duplicate application root/page fills.

For an image background, put the delivered image on this same content surface, record its crop,
position and opacity, and keep controls as real elements above it. Use a separate decorative
child when image opacity differs from content opacity. Do not reduce the whole page's opacity.
See [layout conversion](../../../spatial-design-to-app/app-reference/common/layout.md).

## Component surfaces

Use each family's README and its Style adaptation preview examples. For components with a root `modifier`,
`::part(surface)` background-image with a uniform translucent gradient represents an app tint
painted over the component's glass. Preserve the underlying material fill; a gradient is not a
new native material. Border and image overrides map to that same modifier. For Basic variants,
Subwindow and attachment content, decorate the actual authored content root instead.

Use supported color/configuration parameters when supplied. A Web override that can reach a
larger area than the native API is not permission to promise full-surface customization. In
particular, Toolbar groups, TabBar items/expanded content, Snackbar content slots and Coachmark
image slots have different decoration bounds; read their family notes.

For explicit `surface-*` attributes, use the [shared Modifier rules](modifiers.md).

## Review and handoff

Show the main page and its opened secondary surface together. Check the chosen style across
backgrounds, foreground contrast, selection, hover and disabled states. For 3D UI, include the
panel and its surrounding scene/reference so the design direction remains coherent.

Check the full window edge and affected destinations using
[surface hierarchy](../preview-review.md#surface-hierarchy-and-content-boundaries).
Carry the background owner, page organizers and shell setting into the existing handoff.

The authored tint, alpha, border, radius and artwork belong to the application and must survive
native restoration. Link their actual Preview node/styles in the existing handoff. Explain Web
limitations only for specific rendering mechanics such as glass blur, environment mixing or
spatial depth. Do not classify an authored main-window color as `Web only` merely because its
underlying glass is simulated. Record genuine unsupported API cases for resolution.
