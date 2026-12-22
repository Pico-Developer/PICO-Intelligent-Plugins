# PICO Auth CLI Reference

Use the second-level `pico-cli auth` commands established by the parent Skill. All standard
examples below use that facade, which resolves the same catalog artifact and returns the child
exit code. The catalog-selected direct command and `pico-cli tool exec pico-auth` remain
paths for child-only global options.

| Catalog-selected child command | pico-cli facade          |
| ------------------------------ | ------------------------ |
| `<auth-command> login`         | `pico-cli auth login`    |
| `<auth-command> status`        | `pico-cli auth status`   |
| `<auth-command> userinfo`      | `pico-cli auth userinfo` |
| `<auth-command> refresh`       | `pico-cli auth refresh`  |
| `<auth-command> logout`        | `pico-cli auth logout`   |
| `--json`                       | `--format json`          |

Resolve `<auth-command>` from the active catalog; do not infer it from the region suffix.

| Login option             | CN                              | ROW/US                         |
| ------------------------ | ------------------------------- | ------------------------------ |
| `--force`, `--no-wait`   | Supported                       | Supported                      |
| `--timeout <duration>`   | Authorization wait time         | Authorization wait time        |
| `--scope <scope>`        | Supported; repeatable           | Unsupported                    |
| `--resume <device_code>` | Resume with the original handle | Unsupported                    |
| Argument-free `--resume` | Unsupported                     | Resume the locally stored flow |
| `--resume-pending`       | Resume the locally stored flow  | Unsupported                    |

Child-only global options such as `--verbose` remain available through the direct command or
`pico-cli tool exec pico-auth ...`.

## Output and help options

| Option               | Meaning                                                       |
| -------------------- | ------------------------------------------------------------- |
| `--format json`      | Emit the child's machine-readable JSON; prefer for automation |
| `--help`, `-h`       | Show the selected pico-cli command's help                     |
| `pico-cli --version` | Show the pico-cli version                                     |

Place command options after the subcommand:

```bash
pico-cli auth status --format json
```

The child uses `--json`, `--verbose`, and its own `--version`. For child-only diagnostics, use
`pico-cli tool exec pico-auth --json --verbose status` or the exact catalog command through the
parent Skill's child-only path. These options are not `pico-cli auth` flags; do not infer the
Auth child version from `pico-cli --version`.

## `status`

```bash
pico-cli auth status --format json
```

On macOS and Windows, this command reads local state only without server requests, credential
refresh, or pico-cli update/telemetry maintenance. Linux returns
`PICO_AUTH_STATUS_READONLY_UNAVAILABLE` before starting the child because the pinned store can
migrate or write credentials while reading. Do not substitute the child status command for a
read-only request; generic child execution retains that migration behavior.

The facade pins the selected installation until execution and verified cancellation cleanup end.
This writes installation-use coordination metadata in the managed-tools cache; it does not mutate
login credentials during supported-platform status reads. A read-only cache cannot provide that
execution lease. Status still bypasses update and telemetry maintenance.

The Auth facade checks the active catalog identity before execution. A mismatched installation
can return `MANAGED_CLI_VERSION_INCOMPATIBLE`; inspect `pico-cli tool list --format json`, follow
its reported installation-binding action, and update a ready installation through
`pico-cli tool update --format json`. Preserve the pending request across this repair.

Common fields include `ok`, `authenticated`, `expires_at`, `scopes`, and `reason` (`status` JSON omits a redundant `status` label and cached personal data; read cached profile fields with `userinfo`). A locally valid status does not prove that the server has not revoked the credentials early.

When a login flow exists, status reports pending state and expiry. CN includes `recoverable`,
`action`, and `stage` without returning its device handle. `reason: authorization_pending` means
the flow still needs collection; `reason: login_expired` means it is no longer usable. ROW/US
also expose the public verification URL and resume command. Status never collects browser
authorization.

## `userinfo`

```bash
pico-cli auth userinfo --format json
```

The facade reads cached personal data on macOS and Windows without contacting the server or
refreshing credentials. It writes only installation-use coordination metadata in the managed cache
and skips update/telemetry maintenance. Linux returns `PICO_AUTH_USERINFO_READONLY_UNAVAILABLE`
before child execution because the child uses the same migrating store read as status. Do not use
a generic child fallback to bypass a credential-read-only request. Treat returned fields as
personal data.

| Region | Cached result                       | Login requirement and UID behavior                                                                                                      |
| ------ | ----------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| CN     | `user_info` (omitted when uncached) | Cached information does not prove a valid login; UID can be populated by completed login or refresh after an access-token change        |
| ROW/US | `identity`                          | Requires a valid local login; otherwise exits `3` with `NOT_LOGGED_IN`. Completed login fetches UID; refresh does not fetch missing UID |

Preserve decimal-string UID values exactly; do not convert them to JavaScript numbers. Other
profile fields depend on the existing cache; do not promise a name, phone number, or complete profile.

For an authenticated CN user requesting this information, if `user_info` is absent or `null`, or
`user_info.uid` is missing or `null`, refresh once and read the cache again:

```bash
pico-cli auth refresh --format json
pico-cli auth userinfo --format json
```

Check `status` first in the same credential-store context. Resume any valid pending login before
recovery; a signed-out user with no valid pending flow needs login, and `STORE_UNAVAILABLE` needs
storage diagnosis. A missing UID alone does not mean the user is signed out.
After login or resume, re-read `userinfo` and skip refresh if UID is already present.

Inspect both exit codes and JSON, including the second result's `user_info.uid`. CN device reporting
and UID persistence are best effort: a refresh can succeed when the report fails, times out, returns
no numeric UID, or cannot save it. An unchanged access token does not trigger a new report. If UID
is still missing after this attempt, report the limitation and stop; do not repeatedly refresh,
force login, or remove credentials. Follow the `refresh` error guidance for unsuccessful refreshes.

For ROW/US, inspect `identity.uid`. Missing identity fields are a cache limitation; do not refresh,
force login, or clear credentials to fill them.

## `login`

```bash
pico-cli auth login --format json
pico-cli auth login --timeout 120s --format json
```

- `--timeout <duration>` sets the authorization wait time and accepts `ms`, `s`, or `m` units.
- CN-only `--scope <scope>` requests an additional scope and can be repeated; ROW/US reject it.
- A valid existing login is preserved unless `--force` is used.
- `--force` performs the regional logout before starting a new login; use it only for an explicit new login or account switch.

CN split flow:

```bash
pico-cli auth login --no-wait --format json
pico-cli auth login --resume '<device_code>' --format json
```

The CN initiation command returns `device_code`, `user_code`, `verification_uri`, and `expires_at` in
JSON mode. Forward only the current `verification_uri` login link to the user exactly as returned
by the CLI. Do not display `user_code` or instruct the user to enter an authorization code:
`user_code` remains in JSON only for compatibility. The current browser flow requires no user-code
input. Guide the user to sign in to their PICO account if needed, confirm authorization, and return
to the CLI. Account sign-in may still require an SMS verification code or password entered by the
user in the browser, not in the Agent conversation.

For CN, keep `device_code` for the same flow's `--resume` command, not for display or browser input. Resume
after authorization without asking the user to supply either code. Exit code `4` with a `pending`
status means authorization is not complete; resume the same flow later rather than starting
another login.

For ROW/US, polling credentials stay in the secure store. Never display, log, request, or pass
`device_code` or `poll_ticket`. Resume without a handle:

```bash
pico-cli auth login --no-wait --format json
pico-cli auth login --resume --format json
```

Keep one active flow across browser handoff and interruptions. CN ordinary `login` returns
`LOGIN_ALREADY_PENDING` for a valid pending request; ROW/US ordinary `login` continues the stored
request. Prefer the explicit regional resume command after browser approval, then check status.

For CN handle-free recovery:

```bash
pico-cli auth login --resume-pending --format json
```

Keep the same region and login-context options used to create the request. CN's two resume modes
perform one authorization check and cannot be combined with each other, `--force`, `--no-wait`,
`--scope`, or `--timeout`. ROW/US argument-free `--resume` cannot be combined with `--force`
or `--no-wait`; it accepts `--timeout` but does not use that value during resume.

`LOGIN_CONTEXT_MISMATCH` means the resume context does not match; the request is preserved and no
authorization check is sent. Resume with the original options.

CN pending resume can return the original `verification_uri` and `expires_at` without exposing the
handle. ROW/US status and pending results include public recovery information. Show the original
link exactly as returned if it was lost; do not construct a new URL or replace the flow.

Local waiting timeout returns `LOGIN_TIMEOUT` and preserves a still-valid request.
`LOGIN_EXPIRED` means the service validity deadline has ended. `LOGIN_SUPERSEDED` means a concurrent
login, refresh, or logout changed the stored record. Check status and use the current authenticated
session, or resume only the currently stored pending request with its original options. Never replay
the superseded operation or overwrite newer state.
`LOGIN_NOT_PENDING` means there is no stored flow to resume; inspect status before starting login.

## `refresh`

```bash
pico-cli auth refresh --format json
```

This command contacts the server and can rotate stored credentials. A requested UID lookup
includes one conditional CN recovery refresh described in `userinfo`; otherwise refresh only when
the user wants to update or validate server-backed login state.

- Success saves the refreshed login state.
- CN refresh success does not guarantee UID availability; inspect the second `userinfo` result for UID recovery. ROW/US refresh does not fetch missing UID.
- `NOT_LOGGED_IN` with exit code `3` means a new login is required.
- A server-confirmed invalid or expired refresh credential removes the unusable local state.
- `REFRESH_FAILED` with exit code `6` represents a temporary, network, or unrecognized refresh failure and preserves local state.

Do not add shell timing output when another process expects pure JSON.

## `logout`

```bash
pico-cli auth logout --format json
```

CN logout removes local login and pending-login state, including cached `user_info` and UID,
without revoking server-side authorization. ROW/US logout first revokes the current refresh token,
then clears local session and pending-login data while retaining installation identity. Failed
revocation preserves local state. Run logout when the user requests it.

After successful logout, `status` reports `authenticated: false`. CN `userinfo` omits
`user_info` when no profile is cached; ROW/US `userinfo` returns `NOT_LOGGED_IN` with exit `3`.

## End-to-end verification

Run this sequence only when the user explicitly requests a full login and logout check:

```bash
pico-cli auth status --format json
pico-cli auth login --format json
pico-cli auth status --format json
pico-cli auth refresh --format json
pico-cli auth userinfo --format json
pico-cli auth logout --format json
pico-cli auth status --format json
pico-cli auth userinfo --format json
```

Verify UID availability separately from refresh success and verify the regional signed-out result
after logout. Do not add repeated refresh attempts to this sequence.

## JSON streams

- Installation-use release failure after child completion emits a separate stderr JSON warning:
  `type: warning`, `code: MANAGED_INSTALL_USE_RELEASE_FAILED`. The child stdout and exit code
  remain authoritative, including pending exit `4`. This warning does not mean Auth failed or
  authorized a new login; continue the original pending flow when the child result requests it.
  The remaining coordination lease can be reclaimed after its pico-cli owner exits. Do not
  rerun login, refresh or logout solely to remove this installation metadata warning.

- Facade preflight failures use pico-cli's diagnostic envelope and `errors[].code`. Installation
  incompatibility and Linux read-only unavailability do not establish that the user is signed out;
  these parent preflight failures use pico-cli's exit code `3`. Follow their update or platform action
  rather than interpreting them as the child's not-logged-in exit code and starting a new login.
- Final successful results are written to stdout.
- Structured errors are written to stderr.
- Interactive login progress can also be written to stderr before the final result.
- Parse stdout and stderr separately, then use the process exit code to determine the outcome.
- Do not classify every stderr object as a failure.
- Preserve `code`, `message`, `recoverable`, `action`, and `stage` when present. Do not compress
  failures to `{ "ok": false }` or infer the specific error from exit code `6` alone.

## Exit codes

| Code | Meaning                                                                            | Recommended action                                                                                                                                                                                          |
| ---: | ---------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
|  `0` | Success                                                                            | Parse the result                                                                                                                                                                                            |
|  `1` | Unknown failure                                                                    | Report sanitized diagnostics                                                                                                                                                                                |
|  `2` | Invalid arguments or `LOGIN_CONTEXT_MISMATCH`                                      | Correct the command; preserve pending state and use its original context                                                                                                                                    |
|  `3` | Not logged in or login state unavailable                                           | Run `login`                                                                                                                                                                                                 |
|  `4` | Authorization pending, `LOGIN_ALREADY_PENDING`, or additional account verification | Complete authorization or account verification, then resume the existing regional flow                                                                                                                      |
|  `5` | Expired request/credentials or `LOGIN_SUPERSEDED`                                  | For expiry, start a new login; for supersession, check status and use the current authenticated session or resume only the currently stored pending request with its original options; preserve newer state |
|  `6` | Network, timeout, or temporary service failure                                     | Check connectivity and retry a limited number of times                                                                                                                                                      |
|  `7` | Local credential storage unavailable                                               | Diagnose access and rerun status; do not refresh, logout, or force login while unavailable                                                                                                                  |
|  `8` | Authorization declined or `AUTH_REQUEST_REJECTED` / `REFRESH_REJECTED`             | For denial, let the user decide; for rejection, check the clock and Auth configuration before retrying                                                                                                      |

## Safety

- Treat every user-supplied scope, device code, duration, and other value as opaque data. Pass each
  value as exactly one shell argument using shell-safe quoting or escaping; never splice it into
  options, operators, redirections, or command fragments.
- If a value cannot be represented safely, stop and ask the user for a safe input form.
- Never display or save tokens, private keys, authorization headers, or request signatures.
- Do not enable shell tracing around authentication commands.
- CN `device_code` is a login-flow handle; keep it internal for resume. ROW/US polling credentials
  stay in the secure store and must never be displayed, logged, requested, or passed as arguments.
- Do not display `user_code`, even when it is present in compatibility JSON or login progress.
- Do not approve browser authorization for the user.
- Report only login status, expiration, granted scopes, the next action, and recoverability.
