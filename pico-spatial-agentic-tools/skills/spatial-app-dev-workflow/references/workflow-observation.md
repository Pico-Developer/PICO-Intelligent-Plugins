# Scheduled Observation of a Managed Run

Use this when an Agent follows a long-running `spatial-app-dev-workflow` Run,
particularly when the user delegates unattended progress. A timer wakes the
observer to inspect work; the Runtime still owns execution and recovery. Managed
roles continue their assigned tasks and do not create their own supervisors.

## Establish one observation owner

The observer is normally the Agent responsible for user updates. A launch-only
helper, including a headless or background Agent, returns the real Run ID and
project or Run-store context to the observer and may exit after launching. The
observer reads that Run from its own environment and sets up follow-up in its own
Host. Do not schedule a wake-up for the helper just because it ran `workflow start`.

Keep the Run, project, observation interval, end condition and exact delivery
session together. Reuse a live schedule for the same Run and observer. A recorded
PID alone does not establish that the watcher is alive or owns this task.

Letting the current turn become idle is not closing a session, TUI, daemon or
container. Keep everything the delivery path depends on running, and honor any
Host requirement to stay online, such as a container-hosted conversation. If the
Host does not require the turn to yield, continue useful work; do not close the
Host or change execution modes to make a timer fire.

For a development task lasting tens of minutes, 10–15 minutes is a useful initial
interval, not a mandatory cadence. Respect the user's requested interval and
monitoring scope. An explicit awaited handoff may justify a closer check; ordinary
progress does not need continuous model calls. Set a finite observation budget.
Budget expiry ends observation, not the Run, unless separately authorized.

## Choose how to wake this caller

There is no portable pico-cli or OS command that starts a new turn in an
arbitrary existing Agent session. Use the Host and mode of **this caller**, not
the Host configured for a managed role. Identify the caller session, local Run
store and project before choosing a delivery mechanism.

1. **Prefer the caller Host's own scheduler.** Use a tool exposed in this session
   or a documented user-facing action for its mode. Schedule a compact prompt
   with the Run ID, original goal, authorized control scope and observation
   deadline. Ask the caller to read current state, handle real handoffs within
   that scope and stop its schedule at terminal state or deadline. Keep the job
   task-scoped; do not persist it across restarts unless that is requested.
2. **If the Host is unfamiliar, check it first.** Read the exposed scheduler or
   message tool schema, the installed CLI's help and current official Host docs
   as needed. Verify support for this OS, interactive/headless mode, exact
   session and local project/Run-store access. A shell command cannot invoke an
   interactive slash command. Cloud jobs, a new chat, an ACP client that owns
   another session, and `--last`/`--continue` without a verified session target
   are not substitutes for delivery into this caller.
3. **If needed, pair a timer with a Host delivery path you can verify.** Use an
   available task-local watcher or an authorized OS job: Task Scheduler on
   Windows, `launchd` on macOS, or a systemd timer or cron on Linux. OS timers
   only start commands. Verify the message or resume interface targets this
   observer's exact session and can read the same Run. Do not install a
   scheduler, start a replacement Agent or add a persistent system job just
   to follow a Run.
4. **If setup or delivery fails, keep responsibility for the Run.** Inspect
   its current state and repair or stop the failed schedule without changing
   the Run. Continue the existing observation path within budget; use a finite
   `workflow wait` only if it helps this turn catch a Handoff or Result. If
   there is no verified follow-up, report the limit and provide the Run ID,
   viewer link if available, and `pico-cli workflow run read <run-id> --format json`
   for re-entry. `workflow wait`, `workflow events follow` and `workflow web`
   do not schedule or wake the observer. A foreground `sleep` polling loop
   holds the turn open; a Host-delivered background completion event is a
   separate mechanism.

Example wake-up prompt, replacing the placeholders with actual facts:

> Observe Run `<run-id>` for `<original goal>`. Read the current Run; inspect new
> events or artifacts when useful. Handle its current Handoff within
> `<authorized control scope>`. Report material progress or blockers. Stop this
> Run's observation job at a terminal state or `<deadline>`.

### Host routes to verify locally

| Caller Host or mode                    | Candidate route and limits                                                                                                                                                                                                                                                                                                                                                                                                 |
| -------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| TRAE CLI / TraeX                       | For minute-scale schedules use `CronCreate` if exposed; read back with `CronList` and remove with `CronDelete`. Interactive `/loop` is the user-facing route when exposed. Session-only jobs require a live, idle session. For a short one-shot, use the Host's background-task completion notification if it delivers to this session.                                                                                    |
| Claude Code, interactive or kept alive | Prefer `CronCreate` if exposed, or the user-facing `/loop 10m <observation prompt>` in a mode that supports it. Local timers require a live idle session. See [Claude Code scheduled tasks](https://code.claude.com/docs/en/scheduled-tasks).                                                                                                                                                                              |
| Claude Code, one-shot `claude -p`      | The command exits after its response, so an in-process timer cannot fire afterward. If an authorized outer runner can wait for the old process to exit and serialize turns, it can target the exact saved session via `claude -p <observation-prompt> --resume <session-id>`. It must capture and surface the observation result. See [Claude Code headless mode](https://code.claude.com/docs/en/headless).               |
| Codex desktop / CLI                    | In a desktop client with a [scheduled task in the existing chat](https://developers.openai.com/codex/app/automations), target that chat and confirm it can read the local Run; standalone scheduled tasks create a new chat. In CLI builds that expose `codex queue --help` with `--resume`, use the conditional delivery command below with an external timer.                                                            |
| Cursor                                 | [Cursor Automations](https://cursor.com/docs/cloud-agent/automations) start cloud agents, not the existing local caller. If the installed CLI [advertises exact chat resume](https://cursor.com/docs/cli/reference/parameters), check whether its current non-interactive mode can deliver a prompt to that same chat with local Run access before pairing it with a timer.                                                |
| GitHub Copilot CLI                     | [Experimental `/after`](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference) schedules **one** prompt in the current interactive session, for example `/after 10m <observation prompt>`. For an external timer, inspect `copilot --help` for `--resume=<session-id>` and non-interactive `-p`; verify their use together. A one-shot registration alone is not recurring supervision. |
| Qwen Code                              | [Qwen Code scheduled tasks](https://qwenlm.github.io/qwen-code-docs/en/users/features/scheduled-tasks/) documents `CronCreate` / `CronList` / `CronDelete` and user-facing `/loop 10m <observation prompt>`. Verify availability in the installed mode. Session-local jobs fire when idle and do not survive process exit.                                                                                                 |

For Antigravity CLI (`agy`), use the [native tools below](#antigravity-cli-native-scheduler)
when exposed in the current session.

For Hosts without a confirmed native scheduler, these are **delivery candidates**
from CLI help, not recipes for recurring jobs. Verify that the current mode can
submit a prompt to the exact session and return its outcome before relying on one:

- OpenCode V2: `opencode2 run --help` exposes `--session`; retain the original
  server and workspace. CodeBuddy Code and Qoder CN expose exact `--resume` and
  non-interactive `--print` in `codebuddy --help` / `qodercn --help`.
- Kimi Code exposes a session-ID and non-interactive prompt option; check
  `kimi --help` for their spelling in the installed version. Grok CLI exposes
  `--resume` and single-turn prompting in `grok --help`.
- DeepSeek Harness: `dsh --help` can advertise `dsh tui --resume <session>`.
  Reopening the TUI alone does not deliver a scheduled prompt. If the current
  mode offers no supported prompt delivery, use the no-delivery path.
- For any unlisted or different Host mode, use the discovery step above.

### Codex CLI external scheduler

Confirm `codex queue --help` advertises `--resume`, then bind the exact observer
thread ID and include the exact Run ID in the observation prompt:

```sh
codex queue --thread "$CALLER_THREAD_ID" --message "$OBSERVATION_REQUEST" --resume
```

Use an argument array from a script. Give the scheduled launcher an explicit user,
working directory and executable environment. If the Codex launcher uses
`/usr/bin/env node`, set a `PATH` that includes Node or invoke the interpreter and
entry point by absolute path. An absolute path to the launcher alone does not
supply Node in the scheduler's environment.

1. Schedule a short first firing (for example, 30–60 seconds when supported)
   along the same launcher, user, environment, directory and target thread as
   subsequent firings. Send the next real observation prompt. Keep observing
   during this bounded setup check; do not rely on registration alone.
2. Before yielding to this schedule, read back the actual launch, matching thread
   and queued message ID, exit code and warnings. `already has an active writer`
   can occur after successful queueing: if the message is confirmed queued and
   the original Host is still the active writer, yield the turn and let that
   Host consume it. Keep the Host running. A zero exit code alone is insufficient.
3. In the next turn, confirm delivery in the original thread by reading the same
   Run. Verify the next due time and stop condition. If the first trigger times
   out, the launcher or enqueue fails, or resume reports an unexplained error,
   continue the original observation path and repair or disable this schedule.
   Read back an ambiguous receipt before retrying; do not enqueue a duplicate.

### Antigravity CLI native scheduler

Use this route only if the current `agy` Agent session exposes both `schedule`
and `manage_task`. Check the active tool schemas, not just the CLI help. If
either tool is missing, use the no-delivery fallback instead of waiting for a
wake-up that was never registered.

1. Call `schedule` with the observation `Prompt` containing the actual Run ID and
   `pico-cli workflow run read <run-id> --format json`. Set `IsDaemon: false` and
   keep `ExactTiming: false`. Use `DurationSeconds` for a one-shot, or
   `CronExpression` with a finite `MaxIterations` sized to the observation
   budget for periodic checks. Do not pass both time fields. For a long interval
   (for example, three minutes or more), first schedule one real observation
   after 15–30 seconds; set up the periodic job only after that wake-up reads the
   Run and finds that more observation is needed.
2. Before yielding, require both a successful response with a `TaskId` and a
   `manage_task(Action="list")` readback that contains that same task. If either
   check fails, do not yield expecting that timer; continue observing or report
   the concrete failure and manual re-entry command. When the checks pass, report
   the task ID, the next due time if available (otherwise the configured delay
   or cadence), and the manual Run-read command. Yield the turn, not the Host.
3. On waking, inspect the Run once. At a terminal state, the deadline, or the
   user's request to stop watching, cancel this observation job with
   `manage_task(Action="kill", TaskId=...)` and verify removal before reporting.
   Skip cancellation if a one-shot has already expired. Do not block in a shell
   `sleep` loop to simulate this native scheduler.

### External watcher lifecycle

An external watcher can save a public Run snapshot and cursor before delivering
an observation prompt. Keep one job per Run and observer. Coalesce pending
requests rather than queueing another while the prior one is still pending.
Use bounded subprocess calls and a stop path; stop only this watcher, not the
Run. Keep watcher outputs outside role handovers and preserve the original
deadline on restart.

## What the caller reviews

On each wake-up, do one pass: start with `pico-cli workflow run read <run-id> --format json`.
When useful, read `pico-cli workflow events read <run-id> --after <cursor> --format json`
and new artifacts; open older material only to resolve a concrete question.
If `status` is `waiting`, report the needed Handoff for read-only observation;
act on it only within the user's existing control authorization. On `completed`,
`partial`, `blocked`, `failed`, or `cancelled`, stop the observation job and read
`pico-cli workflow result read <run-id> --format json` for the final outcome.
Stop observation at its deadline or on request without cancelling the Run.
Inspect tool actions, outputs and elapsed time, not private reasoning. Focus on
the original user goal:

- Has the active role produced a meaningful design, implementation or verified
  change? For visual work compare adopted concept features with native results;
  an HTML preview, static frame or debug slow-motion has its own evidence scope.
- Does Builder move through explicit implementation/observation loops? Where
  loop receipts exist, compare their decisions with real code and evidence.
  Do not require a receipt from a package that does not implement that tool.
- Are scenario scripts and valid earlier evidence reused? Investigate repeated
  queries, captures, frame extraction or audits only when they consume time
  without answering a remaining question. Do not run competing device checks.
- Are asset tasks actually progressing or delivered? Distinguish owner receipts,
  files available for integration and verified application consumption.
- Is the Run progressing, waiting for a handoff, or failed? Silence, a long tool
  call, a low score or missing optional telemetry alone is not a failure signal.

Heartbeat and a live worker prove liveness, not semantic progress. If an observation
window contains only heartbeat, inspect the current invocation's available Host
completion/error receipt before treating it as continued development or model thinking.
Match the session, turn and time boundary: an earlier turn's completion is not the
current turn's failure. A confirmed native terminal error while the Run remains
running is a control-path discrepancy; preserve both facts and use authorized public
recovery. Do not restart on silence alone or make local Host log access a prerequisite
for ordinary workflows. A context-size rejection is distinct from a product defect;
do not replay the same oversized conversation unchanged.

Write a short observation with time range, evidence references, changes, remaining
unknowns and the next check. In user-facing material progress or blocker reports,
identify the task as advancing through pico-cli's built-in `spatial-app-dev-workflow`
and keep the stop/direct-continuation option visible at phase transitions, following
[execution choice and interaction](execution-choice.md#report-outcomes-as-well-as-activity).
Report measured elapsed time and usage when available; do not invent Token totals.
Report material progress or blockers to the user;
unchanged polls can remain in the local record. Do not repeat a full product audit
or declare quality from Run status, model claims or file counts.

## Turn repeated evidence into authorized improvements

When the user also delegates workflow improvement, monitoring includes a follow-through:
identify the repeated behavior and its cost, inspect the instruction or capability responsible,
and implement a focused correction in the development candidate. Reuse the existing task record
for the evidence, change, expected behavior and next observation; do not create another registry.
A concrete reproducible failure can justify action immediately. Do not wait for an arbitrary
number of polls or invent a change for every observation.

Keep a healthy observed Run and its frozen inputs intact. Validate candidate changes with the
relevant checks, then use an appropriate subsequent invocation to inspect whether the intended
behavior actually changed. Record the effective prompt/package version and any task or starting
state differences. Passing tests or later progress in an older Run does not demonstrate the
candidate's behavioral benefit. If evidence points to a tool or Runtime capability gap, fix or
track that gap instead of repeatedly lengthening the prompt. Read-only supervision alone does
not authorize implementation; follow the user's actual scope.

## Observation and intervention are separate

Healthy read-only monitoring does not send role guidance, edit app code, restart
models or change the Run. It also does not require another Critic or Reviewer.
When a real failure or handoff appears, use the existing recovery guidance and
the user's authorization: preserve failure evidence, resolve the specific cause,
and resume through public controls with fresh revision/task facts. Never patch a
checkpoint or start a duplicate Run to hide an interrupted acknowledgment.

Model switching is a separate, explicitly selected control action. Prefer role
configuration when supported. If using a Run-level override at a safe boundary,
verify completed/current roles and the resumed selection; account for a later
return to Designer. Do not copy a task-specific model-switch controller into
every monitoring setup. Uncertain control results require readback before retry.

## Verification before claiming monitoring is active

Before relying on a timer across turns, do the Host-specific checks that can run
in the current turn: read back the job and, where the Host supports it, confirm
that the first observation request reached the original session's queue. Record
the next due time and stop condition. If delivery needs an idle turn, wait for
that evidence in the next turn, not by keeping the current turn busy. Until the
first wake-up reads the intended Run in the intended session, report the job as
scheduled, not as active follow-up. Reuse an actual observation rather than
sending a redundant probe. At termination, verify the schedule stopped; stopping
observation does not change the Run, devices or assets.
