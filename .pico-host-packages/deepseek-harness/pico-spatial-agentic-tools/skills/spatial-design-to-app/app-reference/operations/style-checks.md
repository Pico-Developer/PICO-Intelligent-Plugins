# Source style checks

Use these checks when applicable under [verification](verification.md). A knowledge
lookup does not need an app or validation run. The checker is a source heuristic;
it does not establish visual fidelity, input behavior or runtime window configuration.

## Interface and scope

`validate_app.py` invokes the sibling `verify-design-style.sh` and records its result
in `design_style_result.json` and the verification summary. The shell checker prints
diagnostics and counts; it does not itself write those JSON files. It loads its Python
helpers from its own directory. No other Skill is needed.

```bash
bash scripts/verify-design-style.sh <module-or-source-path> --no-design-colors
bash scripts/verify-design-style.sh <module-or-source-path> --design-color 'brandTint=#AABBCC' --display-p3
```

Run relative to this Skill directory. Pass one or more production source paths.
The wrapper selects `src/main/java` and `src/main/kotlin` roots, including explicitly
selected modules. The checker skips generated/build output, resources and Kotlin
build scripts. Test directories inside a scanned module are excluded. Directory names
above a scan root do not affect which files are checked.

Supply authoritative custom design colors through repeated
`--design-color name=#RRGGBB` / `#RRGGBBAA`; use `--no-design-colors` only when none
exist. These options are mutually exclusive. `--display-p3` checks declared colors
using the documented named-channel constructor; unrelated colors and system roles
are not forced into P3. See [text and colors](../common/text-and-colors.md).

Exit status: **0** means no errors (warnings can remain), **1** means errors,
**2** means invalid invocation. Preserve warnings in the task result.

## What the current checker reports

| Rules    | Errors                                                                                                                   | Warnings or information                                                                                                |
| -------- | ------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------- |
| R1 / R1b | Missing PicoTheme, MaterialTheme use, native ColorScheme mutation, missing or mismatched declared colors                 | Explicit no-design-colors skip                                                                                         |
| R2       | —                                                                                                                        | Custom My*Button warning; missing design import information                                                            |
| R3       | Modifier.hoverable used for custom hover                                                                                 | collectIsHoveredAsState and animateFloatAsState prompt review; they are not blanket animation errors                   |
| R4 / R4b | Fixed backgrounds without source evidence; backgroundMaterial without preceding clip or documented rectangular exception | Material plus fill warning; custom/opaque root switches require manual review                                          |
| R5 / R5b | Unannotated hex colors, hardcoded TextStyle font size, hardcoded disabled alpha                                          | Direct Text styles at or above titleLarge (20sp) warn to confirm accepted design intent                                |
| R6       | —                                                                                                                        | No file-level indication/haptic admission check; haptics remain optional                                               |
| R7       | Imports of library-private DimensionTokens/ColorTokens                                                                   | —                                                                                                                      |
| R8       | Material/Material3 references, wrong AlertDialog import, invalid padding overload, guessed Material-style roles          | State lifecycle, unstable keys, modifier order, placeholder URLs and handmade close glyphs use warning/info heuristics |

`// design-style: fixed-figma-color <evidence>` records an authored fixed color.
`// design-style: rectangular-material <reason>` is the explicit rectangular-material
exception to clipping. `// design-style: custom-glass` and
`// design-style: opaque-root` trigger review of the owning backing switch; they do
not prove it was configured. See [planar windows](../containers/planar.md).
There is no `surface_title` exemption protocol. The title warning is a checker
heuristic, not a new limit overriding an accepted design.

Inspect flagged source in context. Warnings are not proof that a custom component,
border, animation or authored tint is wrong. Keep runtime/design comparison under
the existing Builder/Critic responsibilities; a clean checker result cannot replace it.
