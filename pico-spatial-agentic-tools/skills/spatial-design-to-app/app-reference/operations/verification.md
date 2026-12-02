# Verify application work

For restoration, choose checks for the changed code, affected behavior and project requirements. A knowledge lookup does not need a project or validation run. Implementation checks do not require workflow status or design approval receipts.

In a managed Dev Run, Critic owns systematic acceptance checks and runtime/design comparison. Builder performs necessary local development checks, candidate build and installation/startup confirmation; it may use a focused check to diagnose or repair a concrete problem. This reference does not make the combined validator, a fidelity map, a complete screenshot set or an acceptance sweep a Builder handoff prerequisite. Builder may capture screenshots, compare a relevant region or exercise a flow to answer a concrete implementation or repair question. Choose the scope from that question; the presence of visual resources alone does not require another acceptance round. Controlled reproduction states are useful when needed, while changes to normal startup behavior require an implementation need rather than a screenshot quota. In standalone restoration without Critic, the implementing Agent retains the applicable verification work. Reuse valid results for the actual candidate and design revision instead of repeating them on each role transition.

## Optional combined validator

The combined validator runs source, API, architecture and style checks together. It is not a mandatory step for every restoration. Use it when its architecture conventions and Spatial style rules apply to the target project and task. It scans the selected source trees, not just changed lines; the `source`, `build` and `runtime` options do not independently disable architecture or style rules. For a local change in a project with different conventions, choose relevant source review and project build/tests or runtime evidence instead of refactoring unrelated code to satisfy this bundle. Build/tests and runtime launch are additional scopes:

```bash
python3 scripts/validate_app.py <target> --generation-mode existing_module --design-color brandAccent=#123456
python3 scripts/validate_app.py <target> --generation-mode existing_module --design-color brandAccent=#123456 --checks build
python3 scripts/validate_app.py <target> --generation-mode existing_module --design-color brandAccent=#123456 --checks runtime
```

Replace the illustrative color with actual design colors, or use `--no-design-colors` only when there are none. Use `new_project` for a newly prepared project supplied by the enclosing development task. The default `source` scope runs the combined source/API/architecture/style checks. `build` includes source, Gradle discovery, APK build and JVM tests. `runtime` adds install/launch. Select the scope required by the actual task. Read `.scratch/verification_summary.json`, its `scope`, performed checks, warnings and logs. A passed source scope does not claim a build or launch. A missing device/toolchain prevents claiming the corresponding check passed.

For standalone restoration, use the reviewed Preview and index paths supplied with the design. In a managed Dev Run, use each Preview and index pair registered by Designer. Open the actual index with the [Preview region reader](../../references/reading-preview-regions.md) and compare the affected regions with the running app.

The optional runtime validator flag `--reviewed-preview` binds its receipt specifically to `.scratch/preview-regions.json` and current project inputs. Use it only when that file is the accepted index and a bound runtime receipt is needed.
Use repeated `--design-color name=#RRGGBB` or `#RRGGBBAA` arguments for accepted app colors. For Display-P3 colors also pass `--display-p3`.
In managed Preview runs, declared app colors use Display-P3.

Style checks scan production `src/main/java` and `src/main/kotlin` under target or its `app` module. For custom source sets, pass repeated `--source-root <directory>` arguments. Supply actual production roots; never the project root or a Skill directory.

The `implementation` check covers entry/container legality, supported components and structural source invariants. `scan_implementation.py` is the single source-scan entry; it does not enforce component-count, padding or typography defaults. Review exact component arguments and dynamic expressions against the source design.

## Review the actual requirements

### Counterexample: matching window size while losing content bounds

**Problem:** Preview declares a 1600dp window with a centered content column capped at 1050dp, but the native content fills all remaining width. The outer size matches while content starts, card widths, wrapping and whitespace change.

**Correction:** Carry the declared content max/min dimensions and alignment into the actual layout, then compare the affected region in the existing visual review. The numbers illustrate a source design, not universal window/content defaults. Matching outer dimensions or counting controls does not establish internal layout fidelity.

Inspect real component props/slots, layout, state, callback targets, hidden content, resource packaging/loading, model behavior and window relationships. Use available design information and actual source rather than a copied receipt. Choose visual and runtime evidence when it helps assess the affected design or behavior; source comparison alone cannot establish visual fidelity.

When reviewing implementation against already extracted Figma materials with the available external `d2c_verify_code` tool, retain the fetched XML/preview until review, pass the generated or materially changed application files and explain requested design changes in `ruleContext`. Apply grounded fixes and retain the review outcome. Preserve needed source files before using `d2c_cleanup_temp`. This code check is separate from Designer's extraction task and cannot establish runtime behavior.

Report the checks actually run, their scope, failures, warnings, unsupported requirements and material gaps. Further repair and verification follow the actual task; there is no fixed workflow revision counter or approval receipt. Never claim an unperformed check passed.

For source style diagnostics, options and limitations, see [style checks](style-checks.md).
