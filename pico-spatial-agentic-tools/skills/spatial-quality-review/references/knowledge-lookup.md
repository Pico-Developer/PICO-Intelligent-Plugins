# Versioned knowledge, not memorized rules

## When to query

Query only facts needed by a surviving candidate: thread affinity and callback execution,
resource ownership/release, asynchronous failure modes, declarations/permissions, version changes
or measured-budget guidance. General code reasoning (an unsynchronized read-modify-write,
uncancelled owned job, or a caught-and-ignored result) can be demonstrated from the code itself.
Do not label undocumented SDK behaviour as general Kotlin/Android to bypass this boundary.

## Lookup protocol

1. Record the project's resolved SDK/BOM and selected knowledge line. Configuration alone does
   not establish which binary was built; use dependency/build evidence where the distinction matters.
2. Use `knowledge-query` with a symbol plus a question, such as ownership after a failed load,
   callback thread, or what a close operation releases. Follow that Skill's current source resolver.
3. Read the returned passage and its context. Record version, path/section and revision when
   available; line numbers are optional and must come from the actual source, never invented.
4. Use domain owners for their scope: `spatial-sdk-guideline`, `spatial-sdk-scene-builder`,
   `spatial-design-to-app`, `spatial-accessibility`, and `spatial-app-performance-workflow`.
   Resolve their files through the actual installed catalog, not a guessed Host cache path.
5. If knowledge is unavailable, use a matching installed reference, SDK artifact/KDoc or source.
   State its version and limitations. If none answers, retain an unresolved candidate and the exact
   question. Do not promote it to likely merely by saying "inferred".

The local pre-pass does not query the knowledge service. Its `knowledge.status=not_checked`
means availability was not tested, not that the service is down. The reviewer records real lookup
successes/failures in the report; no additional login/device probe is required for source review.

## Conflicts and historical experience

Distinguish API signatures/annotations, implementation behaviour, normative documentation,
release notes and illustrative samples. Match versions and conditions before comparing them.
A signature proves a type contract; it does not prove every runtime policy. A sample does not
supersede an annotation, and a contradictory KDoc/source pair is not resolved just because one
is newer. Consult the domain owner; if the conflict affects acceptance and remains unresolved,
report NOT_VERIFIED for that requirement and state what evidence would resolve it.

This Skill carries no authoritative "known SDK bugs" table. Historical 6.2 anecdotes about
loading threads, release method names, entity naming or budgets are lookup leads, not rules for
all projects. Do not assert a source is wrong without reproducing its mismatch against a named
version. Confirmed recurring errors belong with the owning knowledge/Skill contract, with both
source coordinates, affected versions, reproduction and recheck/removal condition. Refer to that
owner rather than maintaining a second unversioned correction catalogue here.

## Evidence record

Use a real source identifier such as `KB:<resolved path/section>` or
`SK:<verified skill reference/section>`, with version/revision and optional actual lines.
For code-only reasoning, cite the involved application paths and the causal argument. Record
conflicting or unavailable sources separately from confirmed findings. Redact secrets and user
payloads even when including a reproduction.
