# Styling application surfaces

When a visual style is supplied, compose the main page, opened dialogs, companion windows and
3D UI panels as a coordinated whole. Choose each surface's tint, opacity, foregrounds, borders,
artwork and interaction states for its role. Use the selected component's documented styling
entry; the warm examples are explicit application choices, not new SDK defaults.

## Main window: decorate the content root

Keep `sui-planar-window` as the window shell. Put the intended application background on its
actual content root, so native restoration can apply the same decoration inside
`DefaultWindowContainer` or `WindowContainer`. Neither native entry has a `backgroundColor` or
root `modifier` parameter. Retain the existing glass configuration for translucent decoration.

```html
<sui-planar-window style="width:960px;height:640px">
  <div id="calendar-content" style="display:flex;flex-direction:column;flex:1;min-height:0;
      background:#f7e3c4d6;border:1px solid #71463166;border-radius:32px;color:#48251b">
    <!-- Page header and calendar content -->
  </div>
</sui-planar-window>
```

The root above maps to a decorated `Column`; a stack or horizontal composition can use `Box`
or `Row`. Reuse the existing root when suitable. No particular layout or extra wrapper is
required. Layout-only descendants stay transparent; controls and meaningful content surfaces
keep their own fills. The content border/radius is distinct from the system window outline.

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

The authored tint, alpha, border, radius and artwork belong to the application and must survive
native restoration. Link their actual Preview node/styles in the existing handoff. Explain Web
limitations only for specific rendering mechanics such as glass blur, environment mixing or
spatial depth. Do not classify an authored main-window color as `Web only` merely because its
underlying glass is simulated. Record genuine unsupported API cases for resolution.
