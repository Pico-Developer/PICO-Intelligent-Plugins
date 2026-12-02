# Report shapes (illustrative, not SDK precedents)

## Change review

```text
Verdict: Request changes — retry can create two active workers.
Context: <revision/base>; <BOM and features>; <files/callers inspected>.
[Major][confirmed] <path:line> F2 Restart does not wait for prior worker
  Scenario: stop sets a shared flag false; restart sets it true before the old loop observes false.
  Evidence: <both loops and flag writes; reproduction or complete scheduling argument>.
  Fix: <join, generation or owned cancellation appropriate to this implementation>.
  Source: <application paths and general concurrency reasoning; no SDK fact asserted>.
Existing debt: <unrelated findings, separate>.
Open questions: <unresolved platform fact and evidence needed>.
Coverage: <tools/status/exit codes, actual lookups and versions; device requirements not run>.
```

## Short audit

```text
Health: Needs work — <highest-impact evidence>.
Scope: <revision; files read/sampled; omitted areas>.
F1: <0/1/2/unknown/n/a + evidence>; F2: <…>; … F7: <…>.
Top findings: <same fields as change review>.
Fix order: <impact, repair, regression coverage, then optional architecture improvements>.
NOT_VERIFIED requirements: <specific missing evidence, without inventing defects>.
```

A real report replaces every placeholder and does not inherit a severity or SDK rule from this example.
