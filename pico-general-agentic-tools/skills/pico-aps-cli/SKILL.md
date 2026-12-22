---
name: pico-aps-cli
description: Query PICO AI Generation Service credits through the managed APS CLI in CN, including available and frozen balance, credit packages, expiry and refresh time, recharge page links, and credit ledger transactions. Use for balance checks, recharge URLs, deductions, refunds, grants, freezes, request-scoped transaction history, or reporting ROW/US unavailability without switching regions. NOT for generation or authentication — use pico-sgs-cli or pico-auth-cli. APS does not handle application-store purchases or payments.
license: 'Apache-2.0'
allowed-tools: 'Bash(pico-cli tool list *) Bash(pico-cli tool which pico-aps *) Bash(pico-cli tool exec pico-aps *) Bash(pico-aps-cli-cn *) Bash(pico-cli auth *) Bash(pico-auth-cli-cn *) Bash(pico-auth-cli-row *) Bash(pico-auth-cli-us *)'
---

# APS CLI

Use the catalog-selected managed CLI command directly for APS credit operations. APS is a shared
service; it does not depend on a Spatial or Unity project, a connected device, or the current
working directory.

## When to Use

- Current PICO AI Generation Service credits: available and frozen balance, credit categories,
  credit packages, expiry or refresh time
- The APS Web recharge link or an explicit request to open that page
- Credit transaction history, deductions, refunds, grants, freezes, or request-scoped ledger entries

## When NOT to Use

- PICO application-store wallets, orders, purchases, payments, invoices, or billing disputes
- SGS generation or artifact operations — use `pico-sgs-cli`
- PICO login or credential lifecycle operations — use `pico-auth-cli`
- Generic pico-cli discovery, setup, or diagnostics — use `pico-cli`

## Availability

The Skill name is region-independent. Never infer an executable from a regional suffix. Inspect the
active catalog:

```bash
pico-cli tool list --format json
```

Find `toolId: "pico-aps"`. The top-level `region`, `onPath`, and that entry's `command` are
authoritative. Keep the catalog-selected region for every call. If the entry is absent or
unavailable, preserve the reported compatibility action and do not switch regions. If it is not installed, guide the user to
run `pico-cli setup`.

In ROW and US, the managed APS CLI is unavailable. Stop before authentication or any APS business
command, including balance, recharge, and transaction queries. Report the unavailable
capability and preserve the selected region; do not use a CN command to bypass it.

When the entry is `ready` and `onPath` is `true`, run its exact `command` directly. The current CN
catalog returns:

```bash
pico-aps-cli-cn <args...>
```

Do not derive that name from the Skill name or a region suffix. Only when `onPath` is `false`, or
the exact catalog command fails with `command not found`, use:

```bash
pico-cli tool exec pico-aps <args...>
```

`pico-cli tool which pico-aps --format json` is for path diagnostics, not primary execution. Do not
switch region or use another region's command. For explicit managed CLI maintenance, use
`pico-cli tool update`. Root `pico-cli update` refreshes activated managed CLIs only after it
successfully installs a replacement CLI, and `pico-cli cleanup` removes them.

All examples in references use `<aps-command>` for this exact catalog-selected command.
When using the fallback, replace that executable with `pico-cli tool exec pico-aps` and keep the
same arguments. Keep Auth, APS, SGS and Release in the same catalog region throughout a workflow.
Installed regional packages have their region fixed; environment variables do not switch it.

## Choose a command

Read the matching reference before running a command. For a request spanning capabilities, read
each matching reference and run the commands separately.

| User intent                                                                                        | Command        | Read first                                               |
| -------------------------------------------------------------------------------------------------- | -------------- | -------------------------------------------------------- |
| Current available or frozen credits, categories, package expiry, refresh time                      | `balance`      | [references/balance.md](references/balance.md)           |
| APS Web recharge page URL, optionally opened in the default browser                                | `recharge`     | [references/recharge.md](references/recharge.md)         |
| Credit ledger, deductions, refunds, grants, adjustments, freezes, request IDs, time-range activity | `transactions` | [references/transactions.md](references/transactions.md) |

Do not substitute APS data for PICO application-store wallet balances or historical orders. This
skill cannot create purchases, submit payments, confirm recharge results, inspect invoices, or
resolve billing disputes. A recharge URL is not a completed recharge; a ledger entry is not an
order or proof of payment.

## Run safely

Treat every user-supplied value as opaque data. Pass paths, URLs, IDs, timestamps, and other values
as exactly one shell argument using shell-safe quoting or escaping. Never splice user text into
options, operators, redirections, or command fragments. If a value cannot be represented safely,
stop and ask the user for a safe input form.

Run every APS and Auth CLI command in one user and credential-store permission context. On macOS
these CLIs read the user's Keychain. If the execution environment can sandbox Keychain access,
request host or elevated execution before the first PICO CLI command and reuse that same permission
context for the entire workflow. Do not run APS in a restricted context and diagnose it with Auth
in an elevated context; permission changes do not mean the user's login state changed.

1. Use the selected command with `--json`, adding only supported options supplied or clearly
   requested by the user. In particular, open the browser only when explicitly requested.
2. Check the process exit code before interpreting output. Exit `0` yields one JSON object on
   stdout with `ok: true` and the expected `command`; nonzero exits yield a safe JSON error on
   stderr. The recharge browser-open failure is a special case described in its reference.
3. Report the requested data. Preserve returned URLs, signed amounts, timestamps, time zones,
   identifiers, and pagination semantics.

The CLI owns endpoint selection, request signing, login-state injection, timeout handling, browser
launch, and response validation. Do not reconstruct HTTP requests or signatures, modify the CLI
package, or fall back to a hand-written `curl` request.

## Report results

Use **PICO AI Generation Service credits** as the user-facing credit name; shorten it to
**credits** when context is clear.
Keep CLI names, environment variables, and response fields unchanged. For an explicit balance
request or an APS-backed generation completion, follow the reporting rules in
[references/balance.md](references/balance.md). Do not assume native Agent generation uses APS
credits.

## Recover login

For `AUTH_PENDING` (APS exit `6`) or a pending Auth status, use `pico-auth-cli` to check status
and resume the existing request in the same region: CN uses `--resume-pending` or the original
handle. Preserve the request across waiting timeouts.
For context mismatch or superseded requests, inspect current status before continuing APS.
Do not logout or force a new login merely to recover a pending request.

When an APS command exits `3` with `code: NOT_LOGGED_IN`, preserve its sanitized error. Inspect
`stage` before diagnosing it: `auth_store` means the local credential read failed and the request
was not sent; `auth_inject` means refresh, signing, or header injection failed and the request was
not sent; `backend` means the request reached APS and was rejected, so preserve
`details.backend_code` and `details.log_id` when present.

Read `pico-auth-cli` for the regional authentication entry and recovery rules. Run the read-only
`pico-cli auth status --format json` check in the same credential-store-capable permission context
that will run APS.

- If status returns `authenticated: false`, tell the user to run Auth `login` in that same context.
  Do not start interactive login on their behalf. After the user confirms login succeeded, retry
  the original APS command once.
- If status returns `authenticated: true` after APS ran with restricted or different permissions,
  classify the failure as an execution-context mismatch. Do not run `login` or `refresh`; retry APS
  at most once in the same credential-store-capable context.
- If status returns `authenticated: true` and APS already used the same credential context, run
  Auth `refresh`, then `status`, exactly once. If refresh succeeds, do not retry APS automatically.
  Report the original sanitized APS error and its safe identifiers to the user for escalation.
- If refresh returns `NOT_LOGGED_IN`, tell the user to log in. If it fails for another reason,
  report both safe errors. Local `status` alone does not prove server-backed login health.

## Handle errors and protect credentials

Use the safe top-level `stage` before interpreting a request failure. Do not describe `auth_store`
or `auth_inject` as an APS rejection, and do not describe `backend` as proof that the credential
store is empty. Preserve backend `details.backend_code` and `details.log_id`.

| Exit | Response                                                                                                                                                                                       |
| ---- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `2`  | Correct invalid options using the relevant subcommand help                                                                                                                                     |
| `3`  | For `NOT_LOGGED_IN`, follow Recover login. For other business or validation errors, report the error without inventing data                                                                    |
| `4`  | Browser launch failed after a recharge URL was returned; follow the recharge reference                                                                                                         |
| `5`  | If the access key is missing, ask the user to configure `PICO_APS_ACCESS_KEY` in the executing environment. The CLI obtains SK automatically before each APS request                           |
| `6`  | For `AUTH_PENDING`, resume the existing regional login; for `APS_AUTH_FAILED`, follow Auth diagnosis; for network, timeout, cancellation, or HTTP failure, suggest retry only when appropriate |

Never print, summarize, persist, or return AK, SK, Cookie, Authorization, request signatures, or
credential-bearing commands. Do not ask the user to paste credentials into chat.

## Verification

- Inspect both the exit code and parsed JSON from the selected regional command.
- Report only observed balances, transaction records, or the returned recharge link.
- Preserve pagination and timestamps; do not treat a partial ledger as complete.
