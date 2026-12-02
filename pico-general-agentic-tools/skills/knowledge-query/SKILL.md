---
name: knowledge-query
description: >-
  General knowledge-base query entry for PICO development questions. Accepts an
  optional platform, version, or workspace; without them it infers the target
  from the question and project context. Queries the already-connected
  pico-dev-knowledge MCP directly when the target is the current project
  platform, and only switches workspace for cross-platform or cross-version
  questions, restoring the baseline in the subagent. Use for PICO knowledge
  lookups, cross-platform comparisons, and temporary version-specific queries.
  NOT for environment repair, project creation or SDK setup, CLI discovery, or
  persistent knowledge selection — use pico-env-doctor, pico-project-setup,
  pico-cli, or pico-cli knowledge selection instead.
license: 'Apache-2.0'
---

# Knowledge Query

General PICO knowledge lookup through the `pico-dev-knowledge` MCP server, which the general
plugin installs at the user level. The skill accepts an explicit target, or infers one from the
question and project context. Current-platform questions query the already-connected MCP directly;
only cross-platform or cross-version questions temporarily switch workspace, and the switch is
always restored by the subagent.

## Inputs

| Input       | Required | Meaning                                                        |
| ----------- | -------- | -------------------------------------------------------------- |
| `question`  | Yes      | The user's original question. Keep it verbatim for retrieval.  |
| `platform`  | No       | Target platform, such as `spatial` or `unity`.                 |
| `version`   | No       | Target knowledge version, such as `6.1`.                       |
| `workspace` | No       | Absolute target workspace path. Highest priority when present. |

Resolution order is `workspace` > `platform + version` > intent recognition. When an explicit
target is incomplete, resolve it against installed knowledge; if several entries match, ask the
user instead of choosing one.

## When To Use

- A PICO development question needs knowledge-graph lookup.
- The user explicitly asks to search the knowledge base or query the knowledge graph.
- The question is about another platform or version than the project's configured knowledge.
- A cross-platform comparison or a temporary version-specific query.

## When NOT To Use

- Trivial questions answerable from project-local code or bundled skill references.
- Project-local debugging (build errors, config issues) — route to project evidence.
- Environment/setup issues — use general's `pico-env-doctor` in Spatial, Unity, and standalone
  sessions; preserve the actual project and session resource roots.
- Project creation or SDK setup — use `pico-project-setup`.
- CLI command discovery or usage — use `pico-cli`.
- Persistent knowledge installation or saved version selection — use `pico-cli`.
- When no knowledge can be queried — follow [Fallback](#fallback).

---

## Step 0: Discover Tools and Connection

The MCP server is named `pico-dev-knowledge` and exposes `graph_stats`, `switch_workspace`, and
`query_graph`. Different Hosts register tools with different prefixes and normalize separators:
Claude exposes e.g. `mcp__pico_dev_knowledge__graph_stats` (underscores), while other Hosts keep
the original hyphenated server name. Never hardcode a full tool name. Search the available tool
list for entries whose name ends in `graph_stats`, `switch_workspace`, or `query_graph` and
contains `pico-dev-knowledge` or `pico_dev_knowledge`. Pass the matched names through verbatim.

The current-platform branch needs at least `query_graph`; the cross-platform branch also needs
`switch_workspace`. If a required tool is missing, the query protocol is unavailable: state which
tools are missing and follow [Fallback](#fallback). When `pico-cli project detect --format json`
reports `userEnvironment.setupComplete: false` or the current Host is missing from
`userEnvironment.generalHosts`, suggest `pico-cli setup`; otherwise inspect the Host's MCP status
and approval state and use its supported discovery or reconnect action for `pico-dev-knowledge`.
Request a session reload only when the Host requires it to load the registration; do not make a
full-session restart the default repair.

If only `[Unavailable] graph_stats` is advertised, or a health probe reports that the connection
started in unavailable mode, do not enter intent recognition or ask the user to choose a platform.
Run `pico-cli knowledge doctor --format json`, report the returned `KNOWLEDGE_MCP_*` code and
message, and follow
[Recover an Unavailable Connection](#recover-an-unavailable-connection).

Record the discovered full names; they must be passed to the subagent.

## Step 1: Resolve the Baseline and Target

Execute via Bash:

```bash
pico-cli project detect --format json
```

When the caller supplied an engineering project and a separate session resource root, preserve
both as `--project <target-dir> --workspace-root <session-root>` on detection and root `doctor`
calls (including authorized `doctor --fix`). Without a separate resource root, pass the known
target with `--project`; do not substitute the session cwd for a different requested project.

`data.knowledge` is the effective disk selection: `level`, `version`, `platform`, `workspace`, and
`graphExists`. Define the **baseline** as follows:

- If the project selection has a non-null `workspace` and `graphExists` is true, the baseline is
  that absolute workspace.
- Otherwise, if the project selection is unusable and a user-level selection of the same platform
  has a usable graph, the baseline is that user-level workspace.
- Otherwise there is no baseline. Do not switch workspace without a baseline.

The disk selection is not proof of the workspace the server currently serves; a previous question
may have switched it and failed to restore. Treat a usable disk selection as the restore baseline,
not as proof that the connection is clean.

For an explicit target:

- `workspace` is used verbatim and must be absolute.
- `platform + version` is resolved through `pico-cli knowledge list`; use the printed absolute
  workspace path verbatim.
- If only `platform` or only `version` is given, resolve against installed entries and ask the user
  when several match.

Validate that the target version is installed, the workspace exists, `graphify-out/graph.json`
exists, and the workspace's platform/version matches the request. If validation fails, report the
missing target and offer `pico-cli knowledge pull <version>` or `pico-cli doctor --fix`. Do not
silently substitute another platform or version. Choosing a query target does not authorize
installation or a persistent selection change.

## Step 2: Infer Intent When No Explicit Target

Use this priority order:

1. Explicit `platform` / `version` / `workspace` inputs.
2. Platform or version words in the question (`Spatial`, `Unity`, `6.1`, and similar).
3. The project's configured platform and version.

When no platform word is present and the project has usable knowledge, default to the current
project platform. When the question is a cross-platform comparison without a specified target, or
when the cues conflict, ask the user before doing anything that would switch workspace. Never
guess a platform or version when the result would be a switch.

For a cross-platform comparison, the agent decides whether to query one target or several targets.
Each target must independently complete its own switch, query, and restore cycle.

## Step 3: Current-Platform Branch (No Switch)

Condition: the resolved target workspace equals the baseline workspace.

Before the first direct query in a session, or whenever the connection identity is unconfirmed,
run the [Connection Identity Gate](#connection-identity-gate). Once the baseline is confirmed,
call `query_graph` directly. Do **not** call `switch_workspace`, and do not pre-probe
`graph_stats` on a confirmed connection; this is the high-frequency path and must stay lightweight.
If the query fails for a non-permission reason, go to [Handle Failures](#step-5-handle-failures).

If a previous switch was not confirmed restored, treat the connection as dirty: restore the
baseline or reconnect first, then run the current-platform query. If no baseline is available, use
[Fallback](#fallback) instead of guessing.

### Connection Identity Gate

The MCP tools do not report the live workspace. A connection that started with a user-level
fallback can keep serving that fallback after `doctor --fix` repairs the project selection. Treat
the connection identity as unconfirmed when any of these is true:

- This is the first knowledge query in the session.
- A previous `graph_stats` result carried a startup fallback note.
- The disk baseline changed after the connection started, including `doctor --fix`,
  `knowledge pull`, or `knowledge use`.

When identity is unconfirmed:

1. Call `graph_stats` and read its startup fallback note.
2. If the note reports a fallback, or the disk baseline no longer matches the fallback's served
   version, reconnect **only** `pico-dev-knowledge` through the Host's supported action, rediscover
   the tools, and call `graph_stats` again.
3. Continue only after the note is absent or the served baseline matches the resolved target. If
   the fallback is still in use, report its served version instead of the project version.

Once confirmed, keep the fast path for later queries on the same baseline. Re-open the gate when
the disk selection changes again.

## Step 4: Cross-Platform or Cross-Version Branch (Subagent)

Condition: the resolved target workspace differs from the baseline workspace.

If the Agent tool is available, spawn a subagent with the template below. Otherwise execute the
same steps inline and inform the user:

> Note: Executing knowledge query inline (subagents not available in this environment).

The subagent must activate the target before querying and restore the baseline afterward, even
when the query fails. Restoring the baseline is mandatory, not conditional. Retry a failed restore
once for a non-permission reason; if it still fails, report `restoration incomplete` with both
absolute paths. For multiple targets, process them sequentially and restore the baseline after
each target before starting the next.

Permission denial takes precedence over every retry, restoration, reconnect, and fallback rule.
Stop the MCP workflow, do not retry the denied operation in another context, and report the denied
operation and the last confirmed state.

## Step 5: Handle Failures

| Situation                                                 | Action                                                                                                                                                         |
| --------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Permission denied                                         | Stop MCP calls; no automatic retry, restore, reconnect, or handoff. Report the denied operation and any incomplete restoration; wait for user instructions.    |
| MCP tools missing                                         | Inspect Host status/approval; use supported MCP discovery or reconnect; follow [Fallback](#fallback) if the protocol remains unavailable.                      |
| Target not installed, workspace missing, or graph missing | Report the missing target and offer `pico-cli knowledge pull <version>` or `pico-cli doctor --fix`; do not switch.                                             |
| `switch_workspace` fails for non-permission reasons       | Report the attempted absolute path and error; verify `graphify-out/graph.json`; restore the baseline.                                                          |
| `query_graph` fails for non-permission reasons            | Restore the baseline if a switch happened, run `pico-cli knowledge doctor --format json`, relay the failing `code`/`message`, and do not retry until repaired. |
| `query_graph` returns empty                               | Try `query_variants`; if still empty, ask the user to rephrase. Do not switch platforms to improve retrieval.                                                  |
| Subagent times out or errors, without denial              | Main agent restores the baseline if a switch happened; report partial results; run doctor if the query failed.                                                 |
| Unavailable connection                                    | Follow [Recover an Unavailable Connection](#recover-an-unavailable-connection); do not treat the doctor result as proof that the live session is repaired.     |

`pico-cli knowledge doctor` starts a new process and inspects disk state and the launch path; it
does not report the live session's workspace. If doctor is ready but the current connection still
fails, reconnect the MCP instead of repeating setup.

## Step 6: Present Results

Relay a structured summary that includes the platform and version actually queried, whether a
switch occurred, whether the baseline was restored, and the findings. If the Connection Identity
Gate observed a startup fallback, report the fallback's served version instead of the project
version. When the query failed, add a `Diagnostic` section with the doctor code and message. For
multi-platform queries, label every finding with its platform/version instead of merging them into
an unqualified conclusion. Do not change the project's persistent knowledge selection for a
temporary query.

---

## Recover an Unavailable Connection

If only `[Unavailable] graph_stats` is advertised, or a health probe reports that the connection
started in unavailable mode, its diagnostic describes startup state, not current disk state.
`pico-cli knowledge doctor --format json` reports this as
`KNOWLEDGE_MCP_UNAVAILABLE_CONNECTION`: the handshake succeeded, but queries cannot work.

Repeat Step 1 with the same project and session resource roots and inspect `pico-cli doctor` with
those roots. Repair missing dependencies only with the existing authorization rules. Once the
selected graph and graphify are ready, use the Host's supported reconnect / restart-MCP action for
**only `pico-dev-knowledge`**. If disk dependencies are already repaired, reconnect instead of
repeating setup, configure, or downloads. Rediscover the required tools and require a successful
`graph_stats` probe before resuming. The old connection does not reload repaired dependencies. If
the Host cannot reconnect, follow its activation requirements; a full-session restart is not the
default repair. Until recovery succeeds, use [Fallback](#fallback) without switching or querying.

---

## Subagent Prompt Template

```
You are a knowledge-graph query agent. Complete these steps and return a structured summary.

## Task
Answer: "<USER_QUESTION>"

## Info
- Target(s): <TARGETS>
  Each target has: platform, version, absolute workspace path.
- Starting baseline (absolute): <STARTING_WORKSPACE_PATH>
- Starting platform/version: <STARTING_PLATFORM_AND_VERSION>

## MCP Tools
Use these exact tool names (discovered by the caller):
- graph_stats: <GRAPH_STATS_TOOL_NAME>
- switch_workspace: <SWITCH_WORKSPACE_TOOL_NAME>
- query_graph: <QUERY_GRAPH_TOOL_NAME>

## Instructions

First verify that the tools needed for the branch are present in your own catalog. If they are
absent, return the missing names without switching; the caller can execute inline. Permission
denial overrides every retry, restoration, and caller fallback rule below. If any call is denied,
stop the MCP workflow without further calls; report the denied operation and the last confirmed
state, and wait for user instructions. A denied initial activation does not prove a workspace
change.

The tools do not report which workspace they are serving. The starting baseline above is the
usable restore target validated by the caller. If it is missing or known to have no graph, abort
before any switch.

For each target:

1. If the target workspace equals the starting baseline, call query_graph directly and do not
   switch workspace.
2. Otherwise:
   - Call switch_workspace with the absolute target path.
   - Verify the response contains "Switched to workspace: <TARGET_WORKSPACE_PATH>".
   - Call query_graph using its advertised schema:
     - question: "<USER_QUESTION>"
     - query_variants: [<VARIANT_1>, <VARIANT_2>]
     - depth: 3
     - token_budget: 4000
     Select BFS through the advertised traversal option when available; otherwise use the tool's
     default. Do not invent a `mode` or `strategy` parameter.
   - In a finally-style step, call switch_workspace with the absolute starting baseline path,
     regardless of whether the query succeeded or failed for non-permission reasons.
   - If restoration fails for a non-permission reason, retry once, then report
     "restoration incomplete" with both paths.
3. If query_graph returns isError for a non-permission reason, do not retry and do not switch to
   another workspace to work around it. Restore the baseline first, then return the exact error
   text; the caller runs `pico-cli knowledge doctor --format json` and reports the diagnostic.

Return in this EXACT format:

### Knowledge Query Results

**Platform:** <platform> | **Version:** <version>
**Switched:** <yes/no> | **Restored:** <yes/no/incomplete>

**Summary:**
<2-3 sentence overview answering the question>

**Key Findings:**
1. <finding with relevant API/class/concept>
2. <finding>
3. <finding>

**Code Patterns:**
<relevant code snippets or API usage if found in the graph>

**Related Concepts:**
- <concept> — <brief relevance>

**Diagnostic:**
<exact query_graph error when the query failed for a non-permission reason; otherwise omit>

**Explore Further:**
- <suggested follow-up query>
```

---

## Invariants and Concurrency

- The current-platform branch never calls `switch_workspace`.
- A cross-platform or cross-version switch must be paired with a restore in the same subagent.
- One MCP session has one active workspace; serialize queries that may switch so two subagents
  cannot interleave workspace changes.
- After a restore failure, mark the connection dirty; a dirty connection must not serve a
  current-platform query until it is restored or reconnected.
- Never silently fall back to another platform when the requested target is missing.
- An explicit workspace must pass the platform/version identity check.
- Doctor diagnostics describe a new process and disk state, not the live session.

---

## Fallback

When no knowledge workspace can be queried, still answer the question:

After a permission denial, use only already permitted project evidence or bundled references.
Report the denial; do not treat it as a reason to repair dependencies, reconnect, or retry MCP calls.

1. State that the answer does not come from the knowledge graph and why (no MCP connection, no
   installed knowledge, or a missing workspace).
2. Answer from project evidence and the references bundled with the installed PICO Skills, such as
   an installed Spatial `spatial-sdk-guideline` for Spatial SDK API facts.
3. Give the repair action that matches the cause: `pico-cli setup`, `pico-cli knowledge pull`,
   or `pico-cli doctor --fix` for missing dependencies; Host reconnect for `pico-dev-knowledge`
   when dependencies are ready but the connection remains unavailable.

## Verification

- The current-platform branch did not call `switch_workspace`.
- The answer identifies the platform and version actually queried.
- Any cross-platform switch was followed by a confirmed restore, or the incomplete restoration is
  reported with both paths.
- No project or user knowledge selection was persistently changed for a temporary query.
- A dirty connection was not used for a current-platform query.
