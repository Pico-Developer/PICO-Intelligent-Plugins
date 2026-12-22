# Workflow control and takeover

Use the installed CLI and the pinned Run's public contracts. Begin with `pico-cli workflow describe <name> --format json`, then `pico-cli workflow run read <run-id> --format json`. Do not edit private checkpoints or Store files.

## Reuse work after a blocked, failed, or partial result

For a Craft Run, read the terminal summary, error, artifacts and evidence with `pico-cli workflow result read <run-id> --format json`. For a native Session, use its own status and artifact commands. Even with an empty artifact list, inspect known project files and reports. Record what is usable and which checks remain. Follow the package's recovery and ownership rules before starting another writer.

## Inspect a child Run

```bash
pico-cli workflow run read <parent-run-id> --children --format json
pico-cli workflow run read <child-run-id> --format json
pico-cli workflow events read <child-run-id> --format json
pico-cli workflow guidance targets <child-run-id> --format json
```

Choose the entry in `children` for the relevant `nodeId` and `attempt`. Use its
`childRunId` for the following commands. An empty child list means the Run
currently has no recorded direct children. Submit guidance only to a target
returned for that same Run with `valid: true`.

## Find a role session

```bash
pico-cli workflow run read <run-id> --sessions --format json
```

Match the role (`agentId`) and recorded Host (`agentHost`, when available)
to the session ID. Restores can repeat a session ID. Check `retained` to see
whether the Run still holds the session. This read-only query uses Run records
without opening the Host or reading its conversations.

## Observe a Run with a time budget

Use `run read` for the current Run and `events read --after <cursor>` for new events, using the previous page's `nextCursor`. For live progress in a browser, use `workflow web <run-id>`.

Use `pico-cli workflow wait <run-id> --timeout 30s --format json` when the current Agent turn or a script needs to wait for a Handoff or Result within a finite budget. A `waiting` observation includes its reason, any Handoff, `nextAction` and `timedOut: false`. A terminal observation returns the published Result. On timeout, report the current Run and next action; wait again only within the remaining budget. `wait` observes the Run, but does not handle the Handoff or change execution.

`workflow events follow` is a deprecated live event stream for terminals and streaming consumers. It keeps following through `waiting`, so do not block a caller that needs to handle a Handoff on this command. Neither `wait` nor `events follow` schedules or wakes an Agent. For observation across turns, use the observing Agent's Host to schedule and deliver a follow-up to that Agent's session. Verify the path before relying on it, then use `run read` and incremental `events read` on each wake-up. Keep the Host running if delivery depends on it. A helper that only starts a Run can return the Run ID to the observer and exit.

For a waiting Run, read `waiting.handoff.kind`, `taskId`, `inputSchema`, and the current `revision`. Business Handoffs use their own schema. A checkpoint-recovery Handoff requires repairing its stated external failure before acknowledging. Cancellation terminates the Run; it is not a resumable pause.

## Discover and guide an active task

1. Run `pico-cli workflow guidance targets <run-id> --format json`.
2. Choose an entry with `valid: true` using its declared task/node identity, status and the package Skill's role/responsibility and route descriptions. `responsibility` and dynamic `summary` may be null; the Skill may supply the documented role meaning, but must never supply or guess an invocation identity. Null summary does not block basic guidance. A last-completed node or old snapshot does not prove a current active Agent. `capability` distinguishes supported managed continuation from verified direct steering; every submission still needs its own receipt. A read failure is not an empty target list.
3. Write a JSON file using the exact returned `invocationId`:

   ```json
   {
     "requestId": "guide-1",
     "invocationId": "<returned-target-id>",
     "message": "Use the newly confirmed requirement in this task."
   }
   ```

4. Run `pico-cli workflow guidance submit <run-id> --input guidance.json --format json`, then `pico-cli workflow guidance read <run-id> --request-id guide-1 --format json`.

Admission `accepted` means durable storage. `pending` can mean queued or in-flight; the targets projection exposes pending/sending request state. `delivered` means the Host accepted steering or the managed continuation actually started, not that the Agent adopted or completed the requested change. Inspect subsequent public results. Managed continuation stays within the same task, owner, deadline, permissions and session contract.

Targets can expire between discovery and submit. After rejection, refresh targets; do not replace the target ID on an already used request ID. Internal continuation IDs are not submission recipients: keep the returned business invocation ID. When taking over, inspect outstanding `requests` before submitting anything new.

For `unknown`, query the same request ID and **do not resend**. Uncertain ACP steering makes that connection unusable for successor turns; queued guidance may be undelivered, and retained tasks require the package's explicit session reset. Reset does not retroactively decide or resend the unknown request. There is no generic CLI reset shortcut. Omit `feedbackId`: this release has no Run-level feedback entities, and nonempty values are rejected.

## Pause and resume

Only generated checkpoint-enabled serial LangGraph supports caller pause. Check `workflow describe` → `control.pause.supported` and `beforeNodes`. Domain active pause is unsupported; the public catalog now includes spatial-app-dev-workflow@4.0.0 with generated checkpoint-enabled LangGraph, plus four Domain packages. The public dev supports adopted safe-boundary pause; the four Domain packages do not. Check the installed descriptor and actual pause state.

```sh
pico-cli workflow pause <run-id> --revision <observed-revision> --format json
```

Omitting `--before` requests the next safe root-node boundary. A named target must be in `beforeNodes` and not already dispatched; cyclic targets are unavailable. Active tools and the current node can finish before the pause takes effect. `requested` is not proof of stopping; bounded-read until `waiting` with `taskId: system:pause` and use that new revision.

```sh
pico-cli workflow resume <run-id> --revision <waiting-revision> --format json
```

Resume preserves the Run and completed work. Verify the first continuation or next public Handoff instead of treating acceptance as completion. `workflow pause` takes no request ID: after an uncertain acknowledgement, read the Run and judge by its state and revision. To give the interrupted node's Agent an instruction, add `--input pause-input.json` containing `{"feedback":"..."}`. This is not a replacement for guidance and does not edit private state.

## Model selection and current Host boundaries

Use the actual caller context or explicit paired `--agent-tool <host> --agent-model <model>` values. Explicit selection wins and belongs to the caller; do not replace it with a guessed default. Copilot Auto inherits the ACP `auto` selector. A fixed model A requests exactly A; if the Host does not advertise A, fail rather than silently falling back to Auto. Preserve the requested selector and actually reported model as separate facts. Automatic inheritance requires a reliable context anchor and complete event interval; otherwise provide explicit parameters. Copilot restore, model switching, TUI and Windows behavior still need their own real-environment evidence. Qoder CN Auto inheritance is not supported in this release; select an explicit advertised model.

Managed dev defaults to full tool permissions without repeated per-tool approval. Agents should keep direct reads/writes and handover files in the project. Existing location/symlink checks apply to the corresponding client permission callbacks; native bypass and shell execution do not create a forced project sandbox across Hosts. OS and organization controls still apply. Cursor uses ACP agent mode with full tool access and client permission responses: select the Host's actual `allow_once` option, or its actual `allow_always` option when that is the only allow option. This is not a claim of native Cursor bypass mode or a disabled OS sandbox. Cursor's real environment remains to be validated by QA; that pending validation is not an unsupported-Host declaration.

Submit guidance once to the public managed invocation and inspect its request receipt. Production capability declarations are scoped by distribution, platform and Host. Inspect the actual target capability and receipt; a declaration for one supported combination is not evidence that every Host and delivery path passed real validation. A supported direct attempt may be used; only a definite unsupported/not-delivered result permits the same task's managed continuation. Unknown delivery forbids automatic resend or continuation and requires explicit retained-session reset when applicable. Host `injected` means accepted by the Host; adoption still requires subsequent output. Guidance does not promise interruption of a running tool or immediate behavioral change. Independent asset sessions use the package's actual asset-owner endpoint, not the public guidance targets list.

## Change the goal and hand work to a new Run

The package Skill documents role responsibilities and normal routes. For dev, Planner sets the iteration goal, Designer forms the design, impl_planner arranges implementation, Builder implements and self-checks, and Critic independently reviews. Critic pass returns to impl_planner; the first two reworks return to the same Builder task and the third returns to impl_planner. These responsibilities help interpret a real target; they never generate its invocation ID.

First read `workflow run read`, optionally `workflow snapshot read`, and `workflow guidance targets`. If a suitable Agent is active, guidance may be enough. If it is unknown, ended, or absent, report that fact; do not secretly retarget the message. To replace the current goal, pause or cancel through public commands and wait for actual stopping before another writer takes over the project. Pause admission is not stopping: the active node and tools may finish before the safe boundary. Domain caller pause remains unsupported; inspect the installed descriptor instead of assuming pause is available. Cancel is terminal and cannot be resumed as a pause.

Keep the project, design, evidence, unfinished work and independent asset references in project-local Markdown. For a dev package supporting `startAt: "impl-planner"`, use a new `workflow start <installed-package-name> --input <new-input.json> --format json` with nonempty `existingDesign`, `materials` referencing that handover and the actual `projectRoot`. The package Skill supplies the complete input. The new P must read those files; old Run state is not automatically copied. New task/review history stays separate. Do not edit Store/checkpoints or reuse completed flags. Do not resume the parked old writer after the new Run changed the same project without deciding which execution owns continuation.

The root Run's pause/cancel does not automatically stop an independent asset owner or its known Editor Runs. Query their actual controls, then cancel or explicitly transfer them. Ordinary asset start/guide does not require a root coordinator Handoff; waiting and finish retain their package-defined duties. Do not add a Critic replan verdict, automatic replanning service or dev correction payload for this handover.

## Interrupted execution and checkpoint recovery

For a timed-out or interrupted LangGraph Run, read
`pico-cli workflow run read <run-id> --format json` for its current revision and
failure reason. A Run whose Worker died is published as `waiting` at
`system:checkpoint-recovery` once the Worker's claim has expired (30 seconds by
default). If it is waiting at `system:checkpoint-recovery`, use
`pico-cli workflow resume <run-id> --revision <current-revision> --format json`.
No input file is needed. Pause and business Handoffs use the same command; a
business reply goes through `--input` and the Handoff's published input schema.

Resume checks the recorded processes of the interrupted node before it retries
that node. When none is alive, the retry starts without confirmation. When a
recorded process is still alive or cannot be identified, Resume refuses with a
cleanup failure report that lists what it knows. Stop the processes it lists,
confirm external work has stopped, then use
`pico-cli workflow resume <run-id> --revision <current-revision> --confirm-stopped --format json`.
The confirmation admits the retry and returns the same facts as a warning. An
expired claim alone does not prove stopping. Active ownership, cancellation,
terminal state and invalid checkpoints cannot be overridden. If the command is
interrupted, read the Run before retrying; a prepared recovery Handoff remains
usable with its current revision. A retried node finds the workspace as the
interrupted attempt left it; files already written are not rolled back.

New builds default to a two-hour managed task deadline; guidance continuations
share that budget. Old pinned packages retain their embedded limits. There is no
public timeout override flag. Retry preserves completed nodes and project files;
external side effects are not rolled back. Check installed `workflow resume --help`
for `--confirm-stopped`. If absent, upgrade to a supporting candidate or continue
from preserved work after old execution has stopped. Use public commands and
readable diagnostics; do not search binaries for private calls or edit Run files.
