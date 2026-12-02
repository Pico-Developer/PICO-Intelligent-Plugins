# Execution Choice and User Interaction

Read this when choosing or changing the execution mode, or explaining progress.
Use the user's language. The English examples below illustrate intent, not a keyword
allowlist. Recognize equivalent intent in any language, using context and negation;
do not require an exact phrase. Translate response examples naturally into the user's language.

When referring to this managed execution in user-facing explanations, suggestions,
confirmation questions, launch acknowledgements or progress/control reports, say
**pico-cli's built-in `spatial-app-dev-workflow`**, preserving the identifier when
translating. Internal shorthand is fine; bare "workflow" or "dev workflow" does not
identify this package to a user who may have other workflows. Interpret the intent
table in context: if a generic workflow request could refer to another system,
establish the intended workflow rather than silently starting this one.

## Standard explanation

Use this as the canonical explanation when introducing, recommending or clarifying
the managed mode. Translate it naturally
into the user's language and adapt it to the actual task; preserve the workflow
identifier and the cost warning. Do not recite it on every progress update or
repeat a disclosure the user already understands.

> I'll use pico-cli's built-in `spatial-app-dev-workflow` to advance this app-development task. Its managed roles handle planning, design, implementation, review and verification in a saved Run; I follow the results and handle guidance and control. This may increase Token usage and elapsed time. You can ask me to stop the Run at any time and continue directly yourself, or have me take over directly. I'll preserve the existing work and confirm the previous execution has stopped before handing over the project.

For a new authorized app-development request with no established execution choice,
assess the task and relevant specialist routes to choose direct or managed execution.
When pico-cli's built-in `spatial-app-dev-workflow` is selected as suitable, announce
the choice and launch without waiting for another mode-confirmation reply. Preserve
explicit choices and current execution. Both execution modes aim at complete delivery.
Do not imply that orchestration guarantees a better
result or that an initial choice prevents switching later. The saved Run is
execution bookkeeping; useful progress also lives in project files and artifacts.

When task inputs or the identity of a requested existing workflow are unclear,
clarify that specific gap while continuing independent work. Do not turn the
selected workflow or its cost disclosure into an execution-mode approval question.

## Choose from intent and context

| User intent                                                                     | Action                                                                                                                                                                  |
| ------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| “do it directly”, “do not start a workflow”                                     | Do the work directly. Do not repeatedly offer the rejected mode.                                                                                                        |
| “start the dev workflow”, “use a workflow”, “hand continuation to the workflow” | Launch within the request. Briefly disclose relevant costs/permissions without waiting for another confirmation.                                                        |
| New app-development request without an execution choice                         | Assess the task and relevant routes to choose execution. If the built-in workflow is suitable and selected, announce and start it within the task authorization.        |
| “go ahead”, “continue on your own”, “I will be away”, `/goal`                   | Continue the established task/mode. For a new task without a mode, choose execution from the task and routing context.                                                  |
| “resume the previous workflow (task)”                                           | Identify the existing Run and read its state. Use its supported Resume contract, including checkpoint recovery after timeout; do not silently create a replacement Run. |
| “resume the previous task” without Run context                                  | Continue the known task; do not infer a Workflow Run from this phrase alone.                                                                                            |
| “choose how to execute and finish it”                                           | Choose within the user's delegated scope, explain the choice and workflow costs before launch, and proceed.                                                             |
| “what is a workflow?”, “must we use one?”, “do not start one”                   | Explain or respect the refusal; a keyword in a question or negation is not launch intent.                                                                               |
| “stop the workflow; I'll develop it myself”                                     | Stop through public controls, confirm writer/device inactivity, and hand the project and unfinished work to the user. Do not keep implementing without their request.   |
| “stop the workflow and do it directly”                                          | Stop through public controls, confirm writer/device inactivity, and continue directly as requested, preserving existing work.                                           |

Both modes can perform full implementation, review and repair. Direct execution
can be autonomous; managed execution can receive frequent guidance. Use the
[execution mode policy](execution-modes.md) for explicit choices, existing tasks
and actual capability failures. Longer workflow histories can draw review toward
local details; keep progress tied to the original goal and actual artifacts.
See [review limitations](workflow-limitations.md#review-can-lose-sight-of-the-overall-goal).

Cost and limitation warnings inform the user; they do not require acceptance.
For a selected suitable workflow or an explicit workflow request, say briefly, for example:

> I'll start pico-cli's built-in `spatial-app-dev-workflow` for this task and follow its results. Token usage and elapsed time may increase. You can ask me to stop it and continue directly yourself, or have me take over directly.

Then start within the existing authorization. Do not append "Are you sure?" or
wait for a reply to the warning. Do not repeat disclosures already understood.
Missing required inputs and actual tool permissions remain separate.

## Preserve an existing execution choice

Task judgment and routing apply when establishing a new task's execution mode. An existing
direct task continues directly; an existing Run continues through its own controls.
When the user requests or delegates a switch, announce the choice and proceed
within that scope. Do not treat absence or a request for progress as a mode change,
and do not start a competing writer.

Before the first launch, add the relevant permission fact in plain language:

> Agents in pico-cli's built-in `spatial-app-dev-workflow` use full tool permissions by default, without asking you to approve every operation. Host and machine permission limits still apply.

Do not promise that the workflow is faster, cheaper, more stable, or guaranteed to
finish. Describe observable mechanisms: separate implementation and review roles,
saved Run state, progress inspection, guidance, and supported pause/resume.

## Acknowledge a real launch

After obtaining a real Run ID and Web UI URL, report the accepted goal and provide
both. For example, replacing placeholders with actual facts:

> I've started pico-cli's built-in `spatial-app-dev-workflow` for <accepted goal>. Run: <actual Run ID>. View progress at <actual Web UI URL>. You can ask me to stop the Run and hand over for direct development at any time.

Return the link without forcing a browser window open. If the viewer cannot start,
say that and give the Run ID and current state. Do not invent a URL or imply the
app is already previewable just because its workflow viewer exists.

If following across turns, report the actual [observation setup](workflow-observation.md#verification-before-claiming-monitoring-is-active).
Distinguish a registered schedule awaiting its first delivery from active follow-up.
If delivery fails, the current observer keeps responsibility for follow-up or
gives the user the Run ID and how to re-enter this Run.

## Report outcomes as well as activity

For each substantive progress update, read current state and inspect the available
artifacts. Identify the task as advancing through pico-cli's built-in
`spatial-app-dev-workflow`, so managed role work is not presented as the caller's
own implementation. At phase transitions, remind the user that the Run can be
stopped for direct continuation. Report measured time and Token usage when available;
otherwise retain the possibility of increased cost without inventing numbers.
Report what is finished with links to code, design, screenshots, recordings, APKs,
or other relevant outputs. Explain what has actually been verified, what is being
worked on, and what remains or needs a decision. Include the Web UI link when
available. If no preview exists yet, say so; do not substitute the node name for
the result or label an old screenshot as current.

For a pause, cancellation, or guidance request, distinguish request admission from
its observed effect. Keep the acknowledgment short; return with the actual outcome
when the control takes effect or the observation budget expires.

## Switch without losing work

Starting managed execution is not a commitment to keep using it for the rest of
the task. Honor a user's stop/direct-development request even while the Run is
healthy. If the user will develop personally, hand over and stop implementation;
if the caller is asked to take over, continue after confirming the old writer and
device activity stopped. When the Run fails, stalls, or delivers poor results, the caller can stop it
and continue directly within existing task authorization. Explain the reason and
takeover plan, and honor any current explicit requirement to stay in managed
execution. Do not require a replacement Run, checkpoint repair, or successful
workflow completion before direct continuation. For example:

> Execution through pico-cli's built-in `spatial-app-dev-workflow` is no longer making useful progress. I'll stop its active execution, preserve the existing code and artifacts, and continue directly from the project state.

This is a plan, not proof of stopping. Confirm the old writer and device activity
stopped before editing or operating the device. If stopping remains uncertain,
report that blocker and avoid a competing writer. Follow
[recovery and handover](workflow-recovery.md#continue-directly-or-start-a-new-run).

Carry the same request, decisions, current code, assets, design and verification
evidence into the next mode. Record unfinished work and who owns any independent
asset task. Stop the previous application writer and its device activity before
the next writer takes over. A paused Run can preserve a checkpoint, but resuming
it after another writer changed the project requires reconciling those changes.
