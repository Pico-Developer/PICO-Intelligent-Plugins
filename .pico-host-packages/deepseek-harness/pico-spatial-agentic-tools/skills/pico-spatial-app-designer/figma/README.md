# Figma source reference

Use this reference when the task includes Figma. It supplies source acquisition and interpretation knowledge; combine it with the existing `../design/` knowledge according to the user's task. Text, screenshots and product documents can supplement the same task without a separate mixed-input route.

Read [extraction](extraction.md) for tools and evidence, and [interpretation](interpretation.md) for layout, tokens, components and unknowns. Preserve the original design by default. When the user asks for redesign or spatial adaptation, change the requested parts and preserve the remaining design and style. Spatial adaptation does not by itself authorize replacing colors, typography, artwork or the overall visual identity.

## Tools

The external `codin-d2c-figma-to-code` MCP server provides `d2c_get_figma_data` and `d2c_download_icons`. The Spatial plugin does not install this server. Check the live tool list before using it. Another available source tool may be used when it actually exposes the required design information; describe its coverage rather than assuming equivalent output.

`d2c_get_figma_data` writes node XML and a preview to a temporary directory. Read those actual outputs, not only the URL or tool summary. Download referenced artwork when required and preserve usable source files before cleaning up temporary outputs. The external server's code-review capability belongs to application implementation; extracting a design does not require writing or verifying code.

If the source cannot be read, use a supplied screenshot/export when it supports the task and state the reduced evidence. Otherwise explain the missing access or material. Do not claim the Figma structure was inspected from a screenshot alone.

## Results

Choose results for the requested work: XML and source previews, extracted design notes, assets, or further design artifacts. Keep sources, meaningful structure, explicit values and unresolved requirements recoverable. A source-only extraction does not require producing a new Preview. When extraction is followed by design changes, follow the [Designer entry](../SKILL.md) for the missing work: creating or changing 2D interfaces requires a component-based Preview and review, preserving source style while checking component details. Local changes do not require all six stages. When adopting the [complete design method](../references/complete-design.md), use its corresponding artifacts and checks.

Review the extracted information against the fetched nodes/preview and the requested scope. Identify missing frames, states or resources and distinguish visible evidence from inferred behavior. This is a source-completeness check, not a new scripted review stage or a fixed receipt format.
