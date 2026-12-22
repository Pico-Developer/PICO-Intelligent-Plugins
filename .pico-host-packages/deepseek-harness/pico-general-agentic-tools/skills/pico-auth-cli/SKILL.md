---
name: pico-auth-cli
description: Safely operate the regional PICO Auth CLI. Use when handling browser authorization, login status, pending-flow recovery across Agent interruptions, UID or cached user information, missing cached UID recovery, credential refresh, logout, invalid server-side credentials, business-CLI login diagnosis, JSON output, or CLI exit codes. NOT for model generation or environment health checks — use pico-sgs-cli or pico-env-doctor.
license: 'Apache-2.0'
---

# PICO Auth CLI

Use `pico-cli auth` to manage the local PICO login state through the catalog-selected managed CLI.
Start with a read-only status check, use `--format json` for automation, and never expose sensitive
credentials.

## When to Use

- The user needs to log in, log out, or check auth status for the PICO Auth CLI
- A workflow requires a valid PICO auth token before proceeding
- The user requests their PICO UID, cached user information, or recovery of missing cached UID
- Browser-based authorization flow for PICO services
- A pending browser login must survive an Agent handoff, timeout, restart, or lost browser link

## When NOT to Use

- SGS model generation or asset services — use `pico-sgs-cli`
- Environment or plugin health checks — use `pico-env-doctor`
- Generic pico-cli command usage — use `pico-cli`

## Availability

The Skill name is region-independent. Never infer an executable from a `-cn`, `-row`, or `-us`
suffix. Inspect the active catalog first:

```bash
pico-cli tool list --format json
```

Find `toolId: "pico-auth"`. The top-level `region`, `onPath`, and that entry's `command` are
authoritative. If it is absent or unavailable, preserve the reported compatibility action. If it
is not installed, guide the user to run `pico-cli setup`.

Use `pico-cli auth login|status|userinfo|refresh|logout` for standard authentication: it resolves the same
catalog-selected artifact, maps `--format json` to the child `--json` output, returns the child
exit code, and does not require the managed bin directory on `PATH`.

The facade requires the active managed package to match its pinned catalog. `ready` alone does
not prove compatibility: follow the reported installation-binding diagnostic. If a ready
installation is rejected, run the authorized `pico-cli tool update --format json` and retry
the same pending request. Follow the reported setup/region action for an unavailable entry.

On Linux, the pinned Auth storage can migrate credentials during status and userinfo reads and has
no read-only switch. The facade rejects these requests before starting Auth with
`PICO_AUTH_STATUS_READONLY_UNAVAILABLE` or `PICO_AUTH_USERINFO_READONLY_UNAVAILABLE`. Report this
limitation; do not run login, refresh, or a child fallback to bypass a read-only request. macOS and
Windows retain the credential-read-only entries. Generic child reads can write or migrate Linux
credentials and require that intent to be clear.

`pico-cli auth` execution temporarily pins its managed installation with an installation-use lease. This
writes coordination metadata in the managed-tools cache while keeping credentials unchanged for
`status` and `userinfo`; concurrent setup or cleanup cannot remove the installation during execution. Both reads
still skip update and telemetry maintenance. The cache must permit those coordination writes.

### Child-only options

Use the direct command or `pico-cli tool exec pico-auth ...` only for child-only global options
such as `--verbose`. The following PATH rules apply to those diagnostic calls.

When the entry is `ready` and `onPath` is `true`, run its exact `command` directly. The current CN
catalog returns `pico-auth-cli-cn`, so its direct invocation is:

```bash
pico-auth-cli-cn <args...>
```

Do not derive that name from the Skill name or a region suffix; use the catalog value even when it
differs from this example. Only when `onPath` is `false`, or the exact catalog command fails with
`command not found`, use the stable tool-ID fallback:

```bash
pico-cli tool exec pico-auth <args...>
```

`pico-cli tool which pico-auth --format json` is available for path diagnostics, not as the primary
execution path. Do not switch region or use another region's command. For explicit managed CLI
maintenance, use `pico-cli tool update`. Root `pico-cli update` refreshes activated managed CLIs
only after it successfully installs a replacement CLI, and `pico-cli cleanup` removes them.

## Choose the command

The examples below use `pico-cli auth`; every supported login option keeps its name.

- Check status: run `pico-cli auth status --format json` first.
- Read UID or cached user information: run `pico-cli auth userinfo --format json`; follow missing-UID recovery below when needed.
- Sign in through an Agent: run `pico-cli auth login --no-wait --format json` once and let the user complete browser authorization.
- Resume a pending flow: CN uses `login --resume-pending` or `login --resume <device_code>`; ROW/US use argument-free `login --resume`. Keep the original region and login context.
- Replace the current account: run `login --force` only after the user clearly requests a new login or account switch.
- Refresh credentials: run `pico-cli auth refresh --format json` when the user wants to update or validate the server-backed login state, or once for the CN missing-UID workflow below.
- Sign out: run `pico-cli auth logout --format json` when the user requests logout. CN clears local login state; ROW/US also revoke the current server session.

Read [references/cli-reference.md](references/cli-reference.md) when exact options, JSON behavior, or exit codes are needed.

## Run safely

Treat every user-supplied value as opaque data. Pass scopes, device codes, durations, and other
values as exactly one shell argument using shell-safe quoting or escaping. Never splice user text
into options, operators, redirections, or command fragments. If a value cannot be represented
safely, stop and ask the user for a safe input form.

Keep every PICO CLI command in one user and credential-store permission context. On macOS the
credential store is the user's Keychain. If the execution environment can sandbox Keychain access,
request host or elevated execution before the first Auth, SGS, or APS CLI command and reuse that
same permission context for the whole workflow. Never compare a restricted business command with
an elevated Auth check as if the user's login state changed; changing execution permissions does
not authenticate the user.

If a restricted command already returned `NOT_LOGGED_IN` or `authenticated: false`, do not direct
the user to log in yet. First rerun only `pico-cli auth status --format json` with
credential-store-capable permissions. If that check returns `authenticated: true`, classify the
earlier result as an execution-context mismatch. Do not run `login` or `refresh` solely because the
restricted context could not see the stored credential.

## Core workflow

Show the user only the current `verification_uri` login link, exactly as returned by the CLI.
Guide them to open it, sign in to their PICO account if needed, confirm authorization, and return
to the CLI after browser success. The current browser flow does not require entering `user_code`.
Do not display its value or ask the user to copy, enter, or find an input for it, even when it
appears in CLI JSON or progress. Account sign-in may still require an SMS verification code or
password; let the user enter those in the browser, not in the Agent conversation.

For a developer keeping the original interactive waiting process active:

```bash
pico-cli auth status --format json
pico-cli auth login --format json
pico-cli auth status --format json
```

For an Agent browser handoff, create one split-login request. The resume example below is CN-only;
ROW/US use `pico-cli auth login --resume --format json` without a handle:

```bash
pico-cli auth login --no-wait --format json
pico-cli auth login --resume '<device_code>' --format json
```

Do not display `user_code`; that field remains in JSON only for compatibility. For CN, keep the returned
`device_code` internally as a short-lived handle for `login --resume`, not as user-facing content
or a browser input. After the user completes authorization, resume the same flow without asking
them to supply either code. Exit code `4` means authorization is still pending and can be checked
again later through the regional resume command. ROW/US polling credentials stay in the secure
store; never display, log, request, or pass `device_code` or `poll_ticket`.

Keep one request across browser handoff and Agent interruptions. While it is valid, never run
ordinary `login` or another `login --no-wait` to wait, extend a timeout, or recover. Browser handoff
and browser success are stages; finish with the original resume command and then check `status`.
A read-only status check does not collect authorization.

For CN handle-free recovery:

```bash
pico-cli auth login --resume-pending --format json
```

Use the same region, credential-store context, and login-context options used to create the request.
This command checks the locally stored request once. A pending result returns the original
`verification_uri` and expiry without exposing the handle, so show that URI exactly as returned if
the browser link was lost. ROW/US recover their stored request through argument-free `--resume`;
follow the public recovery information while preserving the selected region and login context.

- `LOGIN_ALREADY_PENDING`: keep the existing request and resume it after browser approval.
- `LOGIN_TIMEOUT`: preserve the still-valid pending request and resume it in its original context.
- `LOGIN_EXPIRED`: start one new request if sign-in is still desired and show only that new link.
- `LOGIN_SUPERSEDED`: a concurrent login, refresh, or logout changed the stored record. Inspect
  status and use the current authenticated session when available. Resume only the currently stored
  pending request with its original options; never replay the superseded operation or overwrite newer state.
- `LOGIN_NOT_PENDING`: inspect status before creating a new request.
- `LOGIN_CONTEXT_MISMATCH`: preserve the request and resume with its original region and
  login-context options.

The website's "data does not exist" message alone does not establish expiry or account failure.
Preserve its visible text and the matching safe CLI result when choosing recovery.

## Read user information and recover a missing UID

Use `pico-cli auth userinfo --format json` under the credential-read-only platform rules.
CN returns cached `user_info`; ROW/US return `identity` and require a locally valid login.
Keep a decimal-string UID unchanged. Missing cached fields do not establish that the user is signed out.

Read `pico-cli auth userinfo --format json` first. When CN `user_info.uid` or ROW/US `identity.uid`
is present, return only the requested cached fields as personal data. Cached information does not prove that the login is
currently valid. Installing or refreshing tooling does not populate missing cached UID.

If CN `user_info` is absent or `null`, or `uid` is absent or `null`, check `status` in the same credential-store
permission context. Resume a valid pending login with its original options first. A signed-out user
without a valid pending flow needs login; storage or platform unavailability needs diagnosis.
Re-read `userinfo` after login or resume and skip recovery when UID is now present. Do not refresh
when the credential store is unavailable or a read-only facade request is unsupported.

For CN, after establishing authentication, run this sequence once when the requested UID is missing:

```bash
pico-cli auth refresh --format json
pico-cli auth userinfo --format json
```

Check both commands' exit codes and JSON. Refresh success alone does not prove UID was cached;
inspect the second result's `user_info.uid`. If UID remains absent, report that retrieval is
incomplete and stop. Do not loop refresh, force a new login, or clear credentials to fill this
field. Handle unsuccessful refreshes with the existing error guidance. The user's CN UID or user
information request includes this single conditional recovery attempt; do not ask for repeated
confirmation. ROW/US refresh does not fetch missing UID: inspect `identity.uid`, report missing
cached identity when necessary, and do not refresh, force login or clear credentials to fill it.

Read [the userinfo reference](references/cli-reference.md#userinfo) for the UID source, best-effort
persistence, and regional behavior.

## State-changing commands

- `pico-cli auth status` reads local state on macOS/Windows without server requests, credential refresh, or CLI update/telemetry maintenance; it rejects Linux before child execution.
- `pico-cli auth userinfo` reads cached personal data under the same credential-read-only, offline and installation-coordination boundaries as status.
- `refresh` contacts the server and can rotate stored credentials. If the server confirms that the refresh credential is invalid or expired, the CLI removes the unusable local login state.
- CN `logout` removes local state, including cached user information and UID. ROW/US first revoke the current refresh token, then clear local session state while retaining installation identity; a failed revocation preserves local state.
- `login --force` performs the selected regional logout before starting a new login.

Run `refresh`, `logout`, and `login --force` only when the user's intent is clear.

If `status` returns `STORE_UNAVAILABLE`, diagnose credential-store access in the same execution
context, then rerun `status` after access is restored. Do not refresh, logout or force login while
the store is unavailable; these actions do not repair an unreadable record.

## Interpret results

- Evaluate both the process exit code and parsed JSON.
- Final successful output is normally written to stdout; structured errors and login progress can be written to stderr.
- Do not treat login progress as a failure.
- Capture both streams separately and parse each JSON record. Never compress an error to
  `{ "ok": false }` or discard its `code`, `message`, `action`, `recoverable`, or `stage`.
- Do not infer the specific failure from exit code `6` alone.
- After an Auth command returns `NOT_LOGGED_IN`, guide the user to run `login`.
- After `REFRESH_FAILED`, treat the result as a temporary or network failure and do not delete local state automatically.
- For authentication diagnostics, report status, expiration, granted scopes, the next action, and whether the error is recoverable. Return requested UID or cached user information through the workflow above.
- Return cached personal fields only when requested; do not promise a complete profile.
- When `status` reports a valid pending flow, resume it before issuing further business commands.

When APS, SGS, or another business service returns `NOT_LOGGED_IN`, preserve its sanitized error
and establish the credential context before changing authentication state:

```bash
pico-cli auth status --format json
```

If that status reports a valid pending request, resume it in the same context before evaluating
the signed-out branch below. Do not create another request simply because `authenticated` is false.

- Run that read-only check with the same credential-store-capable permission context that will run
  the business CLI. If it returns `authenticated: false`, guide the user to run the catalog-selected
  Auth `login` command in that same context. Do not start or approve interactive login on their
  behalf.
- If it returns `authenticated: true` after the original command ran with restricted or different
  permissions, report an execution-context mismatch. Do not run `login` or `refresh`, and do not
  claim that the user became authenticated because permissions changed.
- If it returns `authenticated: true` and the original command already used the same credential
  context, validate the server-backed state exactly once with `refresh`, then run `status` again.
  If refresh succeeds, do not hide or automatically retry the business failure. Report the original
  sanitized error, including its code, message, and safe diagnostic identifiers, and ask the user
  to send it to that service's developer.
- If refresh returns `NOT_LOGGED_IN`, guide the user to log in. If it fails for another reason,
  report both the safe refresh error and the original business error. Do not infer server-backed
  login health from `status` alone because it reads local state.

## Verification

- Verify the process exit code and parsed JSON from the exact catalog-selected Auth command.
- After login completes, run `pico-cli auth status --format json` in the same credential-store permission context and
  confirm `authenticated: true`. Local status alone is not evidence of server-side acceptance.
- For pending split login, preserve the same flow across handoff and interruption: CN uses
  `--resume-pending` or the original handle; ROW/US use argument-free `--resume`.
- Share only sanitized authentication diagnostics and the returned login link; return cached personal fields only when requested and do not expose codes or credentials.
- For a UID lookup, inspect CN `user_info.uid` or ROW/US `identity.uid` rather than treating refresh success as completion. After an explicitly requested logout check, verify `authenticated: false`; CN omits `user_info` when no profile is cached, while ROW/US userinfo exits `3` with `NOT_LOGGED_IN`.

## Protect credentials

- Never display or save tokens, private keys, authorization headers, or request signatures.
- Do not enable shell tracing or record sensitive process arguments.
- Use `--verbose` only for troubleshooting and sanitize output before sharing it.
- Do not approve browser authorization on the user's behalf.
