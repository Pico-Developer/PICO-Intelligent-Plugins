# Measure the interval that reaches the consumer

Use this reference when evaluating a SpatialML optimization or interpreting saved face-project
measurements. Continue whole-app performance work through `spatial-app-performance-workflow` and its
existing context, topic and report contracts. This reference adds domain semantics, not a parallel
profiler protocol.

## Identify the population before comparing

Record source revision/dirty state, APK/model hashes, SDK, serial/ROM/service identity, profile,
output mask, accelerator requests, diagnostics state and capture window. Keep no-face, acquisition,
tracked face and tracking-loss populations separate. Separate uninstrumented and operator-logging
windows. Sparse once-per-N-frame app logs do not describe every service task.

Name each interval: exposure to readback, submit to readback, graph execution, terminal snapshot,
filter, publication to scene update, surface upload, compositor presentation or optical latency.
Submission/setter/upload acknowledgements are not displayed-frame timestamps. Inference throughput,
camera freshness and display FPS are different rates. A process CPU sum may exceed one core.

## Join before computing

Correlate client and service process/session, task/pipeline, capture, sequence and configuration.
Account for dropped, duplicate, stale and unmatched records. Sum component durations within each
matched chain, then compute distributions; do not add independently calculated p95 values. Record
sample count and exclusions with every statistic. Do not combine filter telemetry from one
instrumented build with an APK that did not emit those events.

## Compare bounded candidates

Select the app's required output first; keep internal intermediates in SpatialML. Budget bytes and
crossings as well as inference calls. Evaluate useful fusion, byte-first image sampling and
CPU/GPU/NPU processing models against the same workload and numerical contract. A CPU model is a
valid candidate against JavaScript; compare invocation and array-conversion costs as well as kernels.
A requested GPU/NPU backend or shared-memory handle does not prove actual delegation, zero-copy
residency, absence of CPU-accessed buffers or pure kernel time.

Do not call a smaller package a speedup or transfer an older per-frame-camera graph's timings to a
new one-time initialization graph. Use a paired current run for performance changes, and wearer or
optical evidence for physical latency/registration claims. Service restart of an unchanged APK
establishes recovery only. Preserve app data, calibration, recordings and binaries during authorized
recovery; serial-pin shared-device work and verify fresh capture progress afterward.

Retrieve current measure-latency and feature-validation guidance. Retain each measurement's original
SDK/APK/workload and collect matched current runs before drawing conclusions about a changed build.
