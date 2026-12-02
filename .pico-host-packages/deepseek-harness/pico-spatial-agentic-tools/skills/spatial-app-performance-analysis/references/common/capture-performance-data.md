# Capture Performance Data

After session context collection is complete, first determine whether the user has provided analyzable data, then decide whether to follow the data capture branch or the primary analysis routing.

- **Trace / SQL / Screenshot / Diagnostic Table Result Available**: Enter "Analysis Workflow Routing" directly, and select the Spatial, Binder, Memory, or CPU scheduling workflow based on symptoms and evidence.
- **No Trace or No Trace Session Loaded**: Enter the data capture branch first. Use `pico-cli perf spatial-trace` for a joint Perfetto and FastPerf capture. After obtaining SpatialFrames, SpatialMetrics, Perfetto Slice, FastPerf, or a live report, return to "Analysis Workflow Routing".
- **Trace Available but Process / Thread Identities Not Confirmed**: First execute `python scripts/spatial_probe.py --trace <trace_path> --package <package_name> --detail --output session-output-<timestamp>/performance-data/trace-probe-detail.json` to generate `trace-probe-detail.json`. The probe will separately detect the target App process and App frame driving thread via `probe_app_identity()`, and separately detect Spatial Runtime, OpenXR Runtime, and compositor candidates via `probe_spatial_runtime_identity()`, then unified scheduling will be performed by `probe_identities()` while maintaining output structure compatibility.

## Capture Confirmation Gate

Before running any on-device capture command, confirm the command and its parameters with the user, and confirm the capture duration as its own explicit step. This gate is mandatory because capture runs against a live device, drives the target App, and takes real capture time; the user may also need to adjust parameters first. It is a normal turn in the session, not a hard stop; capture simply waits for confirmation before running.

Behavior:

1. Present the exact command you intend to run and the resolved parameters, so the user can confirm or modify them before execution:
   - Target app package (`--package`).
   - Capture duration in seconds and the planned `spatial-trace stop` point.
   - Device serial (`--device`).
   - Output root (`--output-dir`).
   - Capture scope: native Perfetto + FastPerf.
2. Confirm the capture duration as its own explicit step, separately from the rest of the command. The duration directly bounds how much of the problem window the trace can contain, so it must not be silently accepted as part of a bulk "run as-is": call out the resolved `--duration` value on its own and ask the user to confirm or change it before proceeding. Only after the duration is explicitly confirmed do you treat the remaining parameters as a group.
3. Wait for the user to confirm the command or provide modified parameters before executing it. Apply any user-provided parameter changes and re-show the final command when they are substantive.
4. Prefer a structured confirmation capability when the host agent supports one (for example `AskUserQuestion`): first ask the user to confirm the capture duration as a dedicated question (offer the resolved value plus common alternatives such as shorter/longer, and an `Other` free-text option). Then offer the full resolved command as the default "run as-is" option, plus an option to adjust the remaining parameters (serial, scope, output). When the host has no such capability, present the duration on its own line for confirmation and then the command in plain text for the user to confirm or edit. Do not hard-depend on any specific tool being available.
5. Run the gate once per capture. Skip it only when the user has already explicitly authorized this exact capture command (including its parameters, duration included) in this session. If the parameters change afterwards, confirm again. A duration, package, or device mentioned by the user in prose (for example "capture 30 seconds on the device") authorizes only that single value, not the full resolved command; whenever the remaining parameters were defaulted or auto-resolved (foreground package inferred via `check_foreground.py`, single attached device, default output root/scope), the complete command MUST be shown in full and approved before execution. Resolving every parameter automatically is not an exemption. In a headless single-turn session, emit the plain-text duration confirmation and the full command and stop the turn — never execute a capture command in the same turn that first presents it.
6. Before the reproduction step is required, remind the user to reproduce the problem scenario during the capture window so the trace actually contains the anomaly.
7. If the APK type is `NOT_DEBUGGABLE` (release build), state the evidence impact before capturing: system Perfetto trace, `SpatialFrames` / `SpatialMetrics`, and `fast-perf` remain available. Continue without blocking (per the Environment Confirmation Gate rule).
8. When the selected target is an emulator, include the read-only property probe and the 8-second FastPerf SPR FPS warm-up in the capture plan. After approval, run [Emulator Capture Preflight](emulator-capture-preflight.md) before `spatial-trace start`. Sustained low SPR FPS requires an explicit continue-or-stop confirmation; the property value and low FPS do not automatically block capture. An `inconclusive` preflight must be retried before capture.

**Recommended: Native Spatial Trace Capture** (captures Perfetto and FastPerf together):

```bash
pico-cli perf spatial-trace start \
  --channel perfetto,fast-perf \
  --package <package> \
  --device <serial> \
  --output-dir ./session-output-<timestamp>/performance-data
# Reproduce the issue, then stop with the capture ID returned by start.
pico-cli perf spatial-trace stop <capture-id>
```

Read `spatial-perf-trace.json` after stop. Its `channels.perfetto.tracePath` and `channels.fast-perf.reportPath` are the authoritative artifact paths and prove their capture status.

For emulator targets, save `emulator-capture-preflight.json` beside the capture output. It is evidence about whether the emulator environment can support a baseline; it is not a performance diagnosis of the target App.

See [tools.md](tools.md) for detailed parameters.

- **Only Phenomenon Description, No Evidence**: Output minimum data requirements first, prioritizing requests for trace or `pico-cli perf live run` results; do not provide root cause conclusions directly.

After data is ready, return to SKILL.md to enter the analysis workflow routing.
