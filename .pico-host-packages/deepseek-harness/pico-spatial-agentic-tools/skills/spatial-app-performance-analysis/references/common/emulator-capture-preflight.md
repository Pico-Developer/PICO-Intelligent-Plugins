# Emulator Capture Preflight

Run this preflight only when `check_device.py` has identified the selected target as an emulator and the user has approved the preflight as part of the capture plan. The preflight is read-only: do not call `adb setprop`, restart the emulator, or modify its VSYNC configuration.

The goal is to identify emulator conditions that deserve user confirmation before capture. It does not diagnose the target App. Sustained low SPR FPS can indicate a device-state issue, but does not by itself prove an App defect, a compositor root cause, or that capture must be blocked.

## Inputs

Use the confirmed device serial and the session performance-data directory:

```bash
pico-cli adb getprop persist.emulator.vsync_adjust.enable \
  --device <device-serial>

pico-cli perf live run \
  --device <device-serial> \
  --package none \
  --duration 8 \
  --report-mode \
  --save \
  --output <session-output>/performance-data/emulator-preflight-fast-perf.json
```

Record the exact commands, serial, property result, and report path in:

```text
<session-output>/performance-data/emulator-capture-preflight.json
```

## Verdict

Use `summary.sysFps.p50` as the SPR FPS p50. It represents the complete sampled time series, including forward-filled `rawData[].sysFps` values. Separately count source samples from numeric `rawData[].sysFps` rows whose `filledFields` does not contain `sysFps`; this prevents a report composed entirely of forward-filled values from qualifying.

| Condition                                                            | Verdict                 | Capture behavior                                                                                                              |
| -------------------------------------------------------------------- | ----------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| At least 5 source SPR samples exist and SPR FPS p50 is at least 30   | `ready`                 | Start the approved `spatial-trace` capture.                                                                                   |
| At least 5 source SPR samples exist and SPR FPS p50 is below 30      | `confirmation_required` | Explain that SPR FPS is persistently low, ask the user to check the device state, and explicitly confirm whether to continue. |
| Fewer than 5 source SPR samples exist or the report cannot be parsed | `inconclusive`          | Do not start capture yet. Repair the data path or rerun the preflight.                                                        |

Record `persist.emulator.vsync_adjust.enable` as context only. `true`, `false`, an absent value, or an unreadable value does not determine the verdict and must not block capture by itself. If it is `true` when SPR FPS is persistently low, include the enabled low-power mode in the explanation to the user.

The `30 FPS` floor only triggers device-state confirmation; it is not a product performance target or an automatic baseline eligibility gate. Do not use it to claim that an App meets or fails frame-rate requirements.

## Required Result Record

Write a compact JSON result with this shape:

```json
{
  "kind": "emulator_capture_preflight",
  "verdict": "ready",
  "baseline_eligible": true,
  "device_serial": "<device-serial>",
  "vsync_adjust_enable": "<property-result>",
  "spr_fps": {
    "time_samples": 8,
    "source_samples": 5,
    "p50": 90,
    "report": "emulator-preflight-fast-perf.json"
  },
  "limitations": []
}
```

For `confirmation_required`, pause before `spatial-trace start`. If the user chooses to continue, record the low SPR FPS warning and explicit confirmation, then proceed; if the user declines, stop the capture flow. For `inconclusive`, set `baseline_eligible` to `false` and rerun the preflight after repairing the data path.

## Recovery

- Property `true`: record it as low-power-mode context. Do not change it or block capture based on it alone.
- Low SPR FPS: ask the user to check the device state and explicitly choose whether to continue. Do not require the target App to be stopped or infer that no App is running.
- Missing samples: confirm ADB/logcat availability and that the emulator emits Spatial Runtime FPS metrics, then rerun.
- User chooses to continue: preserve the warning and confirmation in the session summary, then start the approved capture.
