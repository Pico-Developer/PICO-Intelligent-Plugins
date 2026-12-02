# Execution Mode Policy

Read when choosing or changing execution mode. An assigned managed role keeps its current mode.

## Choose How to Execute

**Direct execution** means the current Agent does the work, autonomously or with
user input, following this Skill's development guidance. **Start the dev workflow**
means launching pico-cli's built-in `spatial-app-dev-workflow`, an orchestrated
workflow provided by `pico-cli workflow`. It handles similar application
development tasks through managed planning, design, implementation and review
roles, with persisted execution state. The caller follows progress, reviews
artifacts, and handles guidance and control. Both modes aim at complete delivery;
the difference is how execution is organized, not whether review and verification
are needed. Use the [standard explanation](execution-choice.md#standard-explanation)
when introducing or recommending the managed mode.

Choosing managed execution does not lock the task into that mode. If it fails,
stalls, or produces poor results, the caller can stop it and take over directly
within the task's authorization; a new Run is optional. Explain the change,
preserve and inspect existing project outputs, and confirm the previous app writer
and device activity stopped before taking over. Resolve independent asset/Editor
tasks separately. Do not keep a failing Run alive merely because it was selected
earlier; honor any current explicit instruction to remain in managed execution.
See [recovery and handover](workflow-recovery.md#continue-directly-or-start-a-new-run).

For a new authorized app-development task covered by this Skill, use the request,
project state, specialist routes and available capabilities to choose direct execution
or pico-cli's built-in `spatial-app-dev-workflow`. This remains a task judgment;
there is no blanket managed default. Once the workflow is selected as suitable,
briefly announce the choice and relevant costs, then start without asking for another
execution-mode confirmation. Reading reference material, answering a question,
or a design-only/tool-only request does not start an app Run. A short request,
absence or `/goal` alone does not select a mode.

Respect an explicit direct/managed choice and an established preference for this
task. Continue an existing Run through its public controls; preserve an existing
direct task unless the user requests or delegates a mode change. Do not start a
duplicate Run or reselect the mode from inside a managed role.

Use direct execution when selected by the user or task judgment, or when the
managed package cannot serve the requested task. Base a capability fallback on the installed contract
or an actual failure, reuse the existing recovery path where useful, and explain
the reason. Respect an explicit requirement to stay managed. Do not silently
change an established mode solely because the task is small or the caller lacks a monitoring scheduler.

Role startup, context loading, handoffs and review can increase Token usage and
elapsed time. Describe this as a possibility, not a claim that every managed task
costs substantially more. Report measured time/usage when available and do not
promise better quality, lower cost, faster execution or more reliable completion
without evidence.

Before a first workflow launch, also explain that dev roles use full tool
permissions without repeated per-tool approval, subject to Host/OS controls.
Cost and limitation disclosures are informational, not approval gates. A
selected suitable workflow starts within the authorized app-development request
without another confirmation; missing task inputs and actual tool permissions remain separate.
Explain that the user can stop managed execution and continue directly, either
personally or through the caller. Honor that request even when the Run is healthy;
confirm the previous writer and device activity stopped before another writer
takes over. See the linked recovery and handover guide.
In user-facing introductions, recommendations, launch or switch questions, and
progress/control reports, identify this managed mode as **pico-cli's built-in
`spatial-app-dev-workflow`**. Translate the surrounding words into the user's
language and preserve that exact workflow identifier. Do not identify it only as
"the workflow" or "the dev workflow": the user may have other workflows in their
environment. A generic user mention of "workflow" selects this package only when
the context identifies it; otherwise establish which workflow they mean. Reading
the Skill still does not launch it. Describe direct execution simply as "do it directly".
In each substantive progress update, state that the task is advancing through
the managed Run and report actual results, the current activity and any blocker.
Keep the stop/direct-continuation option visible at launch and phase transitions;
repeat costs when relevant rather than reciting the whole disclosure every time.
The English phrases here are examples, not a keyword allowlist. Recognize equivalent
intent in any language, using context and negation, and respond in the user's language.

Load these references only when relevant:

- [Execution choice and interaction](execution-choice.md): ambiguous intent, launch/switch suggestions, progress updates, and resuming “the previous workflow (task)”.
- [Managed dev workflow](managed-workflow.md): before starting or controlling a Run; roles, input, Web UI, guidance, and responsibility for independent assets.
- [Scheduled observation](workflow-observation.md): when the caller monitors a long-running Run; periodic wake-up, incremental evidence review, and bounded recovery. Managed roles do not start their own monitor.
- [Recovery and handover](workflow-recovery.md): a waiting/failed Run, changing goals, switching modes, or continuing in a new Run.
- [Workflow limitations](workflow-limitations.md): before a first launch and when a Host/control limitation affects the current task. Disclose the relevant consequence, not a wall of caveats.
