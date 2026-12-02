# Review method

## 1. Scope and facts

Record revision, comparison base or working-tree/file scope, application features, resolved BOM,
knowledge line and project conventions. Ask only for facts that cannot be recovered locally.
`--diff-base <ref>` compares committed `<ref>...HEAD`; it does not include uncommitted changes.
`--latest-commit` records HEAD and its parents, comparing a merge against its first parent by default.
Report that selected baseline. A task asking for each parent requires separate comparisons; a root
commit has no parent and uses the empty tree. Default merge `git show HEAD` does not cover this scope.
For a requested working-tree review, inspect staged/unstaged/untracked changes and pass the relevant
file list explicitly. Deletions still need their old callers and owners reviewed manually.

Read changed code, its callers, lifecycle owner and related contracts, not only hunks. For a project
audit, prioritize exposed entry points, resource ownership, thread/state transitions and recently
changed areas; state what was sampled or omitted. No fixed ten-minute preflight or universal full
project scan is required. A small 2D app needs no invented frame loop or geometry layer.

## 2. Collect and confirm

Use the local pre-pass for candidates, then follow relevant F1–F7 questions through the code.
Each finding needs:

| Field                | Evidence                                                                                                                     |
| -------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| Location and scope   | Affected path/line, revision, and causal connection to the change or audit scope                                             |
| Direction and source | F1–F7 plus version-matched source or complete code reasoning                                                                 |
| Scenario             | Concrete input/order/lifecycle event and harmful result                                                                      |
| Confidence           | confirmed: reproduction or complete code-path argument; likely: one explicit bounded assumption; candidate: unresolved facts |
| Fix                  | Smallest correction and whether it changes behaviour                                                                         |

A regex hit cannot confirm a thread, owner or release policy. Comments, debug-only paths,
SDK-owned objects and dynamic asset loading are common false positives. Inspect them before
reporting. Group by root cause. With no credible scenario, drop the defect claim; a requested
architecture audit can retain a clearly labelled improvement proposal instead.

## 3. Severity and verdict

Severity follows reachability and impact, independently of confidence:

| Severity | Anchor                                                                                                                  |
| -------- | ----------------------------------------------------------------------------------------------------------------------- |
| Blocker  | Evidenced critical data/privacy exposure, acceptance-preventing build/launch failure, or applicable release prohibition |
| Major    | Reachable serious incorrect behaviour, lifetime leak, broken essential interaction or unrecoverable user state          |
| Minor    | Bounded robustness or maintenance issue with a plausible consequence                                                    |
| Nit      | Optional style observation only when requested                                                                          |

Wrong-thread or exported-component syntax is not automatically a Blocker: establish the relevant
contract, actual calling path, access controls and consequence. Missing tests are a coverage gap,
not proof of a defect. Recommend an appropriate test when it can catch the concrete failure.

- **Request changes / REWORK:** an in-scope confirmed or well-supported likely Blocker/Major.
- **Approve with comments / PASS:** applicable acceptance evidence is sufficient and no such
  blockers remain. State any nonblocking candidates and limited coverage.
- **Not verified / NOT_VERIFIED:** a material acceptance question cannot be judged. Say exactly
  what evidence is missing. Missing hardware does not invalidate an otherwise source-only review.

Map these meanings into the calling workflow's existing schema; do not create a new gate state
machine. Unrelated pre-existing debt is separate. An old bug newly exposed/worsened by the change
is in scope even if its implementation line is unchanged. In a whole-project audit, old age does
not exempt a defect from the health assessment.

## 4. Audit evidence profile

Use F1–F7 as a short coverage map: 0 (evidenced unmet intent), 1 (partly met), 2 (met within the
inspected scope), unknown (insufficient evidence), or n/a (feature absent, with reason).
Do not average away a critical finding or assign 2 from absence of script hits. A 2D app may have
no frame-loop checks but still needs F2 coroutine/recomposition review. Prefer narrative evidence
over a numeric total; scores compare only the same scope and criteria.

Prioritize confirmed impact, then repairs and regression checks; architecture preferences come
later. Judge intent rather than prescribed file names, classes or number of state holders.

## 5. Report and self-check

Report verdict, context/revision, findings ordered by impact, unrelated debt, open questions and
coverage. Each finding has the fields above. Coverage includes files read/sampled, tools and exit
codes, knowledge lookups and versions, failed/skipped work, and device-only requirements not run.
A short audit normally needs only its evidence profile and the highest-impact findings.

Before sending:

- Every defect has a causal scenario; SDK claims have checked versioned evidence.
- Code-shape performance risks remain candidates until measured by the performance owner.
- Severity reflects impact; confidence and coverage limits are stated separately.
- Old debt is separated without hiding regressions through unchanged code.
- No unrun, failed or missing requirement is called passed.
- Findings avoid source secrets and unnecessary private data; fixes are actionable.
