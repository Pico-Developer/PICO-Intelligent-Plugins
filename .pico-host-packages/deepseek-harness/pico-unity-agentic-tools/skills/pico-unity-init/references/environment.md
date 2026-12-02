# Before opening Unity: Hub, login, terms and license

Run this shared workflow after preparing the selected Editor and Android modules,
before B.6 or D.5. These checks do not require the Editor or MCP relay. Resolve
`$PICO_INIT_SKILL_DIR` to the directory containing the active `SKILL.md`.

## Step 1 — Probe before opening

```bash
python3 "$PICO_INIT_SKILL_DIR/scripts/environment.py" check --unity-version "$unity_version"
```

The helper runs `unity auth status --json`, `unity terms status <version> --json`
and `unity license status --json`. It reports `logged_in`, `terms_accepted`,
`license_active`, `cli_path`, `hub_path` and `ready_to_open`. It prefers the `unity`
command on PATH, then checks the official `UNITY_CLI_HOME`, Windows LocalAppData
and user `.unity` install locations so a stale shell PATH does not hide an
installed CLI. A boolean `null` is an unknown
query result, not a negative result. Inspect the corresponding `checks` error
codes and diagnose it; do not infer sign-out or launch authorization from a
network, local-store, malformed-JSON or unsupported-command error.

`ready_to_open` requires accepted terms (or `no-terms-file` for that Editor) and
an active license. An already valid serial, offline or floating license can open
the Editor without browser login. Sign in only when the selected activation
route or the requested account-dependent operation needs it. A signed-in account
does not prove an active license, and `license status`'s `signedIn` is not its
`active` field. Do not derive the license type from the project's `business_type`.

The Hub check searches PATH and actual executable files in standard OS install
locations. An Editor under `Unity/Hub/Editor` does not establish Hub availability.
If no executable is found, treat Hub as unverified; a custom Hub install can be
verified by its actual executable before offering Hub-specific actions. Missing
Hub does not block a working CLI login/license route. Do not tell the developer
to click **Open Hub** until Hub availability has been verified.

## Step 2 — One browser login, then reconcile local state

When login is needed and the auth probe explicitly reports signed out, run:

```bash
python3 "$PICO_INIT_SKILL_DIR/scripts/environment.py" login
```

This helper probes auth first, skips an existing login, and otherwise starts
exactly one `unity auth login --json`. Native authorization progress is visible
on stderr; its final structured result is on stdout. Tell the developer to
complete Unity's browser authorization while retaining this same process.

- **Host/tool wait yields while the process is still running:** retain the
  returned process/session handle and continue waiting on the same process.
  Do not restart login, kill it merely to issue a status query, or treat
  `browser_authorization_pending` as a failure. Tool wait expiry is different
  from Unity's authorization-session expiry.
- **Unity login exits, including failure or timeout:** the helper rechecks
  `unity auth status --json`. Browser success alone is not the completion signal.
  `status=signed_in` permits continuing to Step 3 even if `login_exit_code` is
  nonzero; retain that mismatch in diagnostics without requesting another login.
- **`status=signed_out`:** confirm the old login process has ended, explain that
  this attempt did not establish a local session, and offer one fresh browser
  authorization by invoking the helper again. After a timeout, use the page
  opened by the new attempt; the old authorization session cannot be revived by
  waiting longer. Allow at most one recovery login per initialization run.
- **`status=query_error` or `process_error`:** show the error codes and diagnose
  the CLI/process environment. Query failure does not authorize another login.
- **User cancellation:** stop and do not retry or write the completion marker.
  If the helper/process was terminated externally, confirm it is no longer
  running before a later explicitly resumed attempt and recheck auth first.

On a repeated failure, stop automatic retries. Record the CLI version/path,
login start/end time, browser-success time if known, process exit code and the
raw local auth status in the developer's diagnostic evidence, excluding secrets.
If the original process survived and browser authorization completed before
expiry but local sign-in was still lost, investigate Unity CLI upstream. This
workflow does not claim to repair the upstream cause of an occasional lost result.

## Step 3 — Terms and effective Editor license

Recheck the environment after authorization. Guide the developer through only
the outstanding steps, using the installed CLI's `--help` when capabilities differ:

- For pending Editor Software Terms, have the developer read and accept them
  using `unity terms accept <version>` or the actual terms dialog. Close that
  Editor before using the CLI terms command. Do not silently pass `--yes`.
- For missing licenses, choose the actual Personal, subscription/serial,
  floating or offline route. `unity license activate --help` documents
  `--personal`, `--serial`, `--floating`, `--file` and `--generate-request`.
  Personal activation requires an eligible user account and explicit acceptance
  of its terms before `--accept-eula`; a service-account login cannot activate
  a user license. Avoid printing serials or credentials in diagnostics.
- Prefer a supported CLI route when Hub is absent. If the actual license needs
  Hub, prepare it with `unity hub install` or verify an existing install, then
  confirm it can start and locate the CLI-installed Editor before directing the
  developer to Hub. Installing Hub is not a mandatory prerequisite for every
  license route, and the existence of its binary alone does not prove it opened.

Run Step 1 again after the developer finishes. Continue to project opening only
when `ready_to_open=true`. Unknown terms/license results or inactive licenses
block opening and completion; a browser success page cannot waive them.

## Step 4 — Verify opening before finalization

After B.6/D.5 launches the selected Editor for `$PROJECT_ROOT`, verify that the
target project actually opened past the terms/license blockers. Use matching
Editor status when its bridge is available, or the target Editor log and visible
project window; do not require MCP before package import installs the relay.
A returned PID or an accepted `unity open` command alone is not this verification.
If opening is still pending, retain the running process and wait; if it fails,
is cancelled or cannot be verified, stop without the completion marker.

Immediately before finalization, rerun the environment check and retain the
existing required SDK dependency checks. Pass `--editor-open-verified` to
`write_config.py` only after verifying the actual open result. The writer also
rechecks terms and active license itself before any config write. Completion
does not claim that an APK was built or a PICO device was tested.
