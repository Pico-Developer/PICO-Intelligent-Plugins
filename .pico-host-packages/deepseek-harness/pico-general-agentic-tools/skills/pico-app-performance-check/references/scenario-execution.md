# Scenario Execution Boundaries

The caller coordinates capture; existing app commands and the owning application procedure handle
launch, navigation and business operations.

## Preparation and Completion Evidence

Prepare before capture. For human participation, wait only when the user asked to wait or an actual
manual prerequisite remains, such as bringing the app to the foreground. Name that action briefly
and state that sampling has not started.

If launch/loading is the measured scene, declare that boundary explicitly. `--foreground` and
`--runtime-form` cannot confirm an app that has not started; declarations alone do not prove runtime
readiness. Do not substitute a warmed-up scene for a startup measurement.

Human completion is user-confirmed unless independently verified. A timer, accepted app action or
chat silence does not prove business completion. Open-ended operation does not establish coverage
of every feature. Record actual completion evidence and significant instruction/response delays;
mark incomplete required operations or unrepresentative coverage with `--incomplete`.

## Interruption and Recovery

On done, stop and evaluate immediately. On "Stop", failed operations or an expired supplied deadline,
stop with `--incomplete "<actual reason>"`. Stop before troubleshooting or changing the operation
plan so idle time is not sampled. Announce stopping only when it takes long enough to need an update.

`start` has no background watchdog. Honor supplied intervals and existing Host deadlines; do not
require a new duration/watchdog for user-completed capture or promise automatic cleanup after Host
failure. If cancellation/termination is observable, stop the same session.

Keep the session path across delayed replies, conversation resume and Agent handoff; silence does
not complete or restart capture. After abrupt Host failure, recover through the persisted session.
The runner does not store chat replies; keep participation and completion evidence in task context.

## Agent Automation

Complete the authorized scene without a human readiness/completion exchange:

1. Resolve application/build, operations and sampling boundary; use the existing authorized build
   flow to attempt Release first. Bind the installed build and record any Debug fallback reason.
   Discover missing command syntax through `pico-cli`.
2. Launch and prepare through the existing app procedure or `pico-app-interaction`, preserving
   eligibility, action receipts and business-completion rules. Do not modify the app or bypass
   unsupported interactions to manufacture coverage.
3. For an already running scene, pass the actual package with `--foreground` or `--runtime-form`.
   Execute an existing scenario through `run`, or use `start` while operating through app tools.
4. Verify actual completion and guarantee same-session `stop` in every terminal cleanup path.
   Mark failed/truncated operations incomplete and evaluate the finalized original report.

## Task Handoff

Preserve actual package/build/device, participation, supplied operations, timing basis, completion
signal/evidence, existing deadline, cleanup owner and session path. These task-level facts complement
the runner's persisted session and allow the next Agent to finish or recover the same capture.
