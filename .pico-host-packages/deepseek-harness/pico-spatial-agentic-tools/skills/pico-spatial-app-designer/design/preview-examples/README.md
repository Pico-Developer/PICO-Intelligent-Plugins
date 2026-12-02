# Preview region examples

Use these examples to exercise the same Preview handoff as both Workflows. From the
Designer's `design/` directory, copy this directory and `design-reference/runtime/`
to a temporary project root with the same relative paths.

## Run

```bash
node scripts/serve_preview.mjs --root <project> --preview preview-examples/character-example/preview.html
node scripts/preview-regions.mjs scan --project <project> --preview preview-examples/character-example/preview.html --handoff preview-examples/README.md --out preview-examples/character-example/preview-regions.json
node scripts/preview-regions.mjs read book-detail --project <project> --index preview-examples/character-example/preview-regions.json
```

Use the returned stop URL or the foreground process handle to stop the server. Follow the
[region reader](../../../spatial-design-to-app/references/reading-preview-regions.md) for
region selection and runtime inspection.

## Character scene

Open the [character Preview](character-example/preview.html). The volume defines its
three dimensions in the Preview. The attached panel stays stationary as the character
turns. Rotate advances 30 degrees and Reset restores the initial orientation. Greet
requires a wave in the native implementation; the placeholder only reports the request.
The source's `scene-design-notes` record model intent and the attachment relationship.
The model is pending production. The inline SVG is a composition placeholder.
