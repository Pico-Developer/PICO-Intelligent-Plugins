---
name: pico-release-cli
description: Operate the catalog-selected PICO Release CLI. Use for vibelab.yaml initialization or synchronization, existing app draft validation, returned VibeLab preview links, review submission, app status, and tag or commit SHA validation through init, add, commit, push and state. NOT for full project release orchestration or authentication — use release-to-vibelab or pico-auth-cli.
license: 'Apache-2.0'
---

# VibeLab CLI

Use the catalog-selected managed CLI command directly for PICO Vibe Lab. It exposes one Git-like
five-command model: `init`, `add`, `commit`, `push`, and `state`. On first release, `add` allocates
the cloud draft and persists `app.id`; `commit` then updates that linked draft. For later releases,
`commit` auto-routes editable-draft overwrite, metadata-only Info Update, or new-build Version
Update.

## When to Use

- Initialize or synchronize `vibelab.yaml` using `init`, or validate and save an existing app draft
- Get the exact returned VibeLab preview link from `commit`, submit review, or inspect existing app draft and build/review state
- Diagnose Release CLI command arguments, regional tag or SHA validation, or draft conflicts

## When NOT to Use

- End-to-end project release orchestration that includes project detection, publishing assets,
  GitHub setup, or Deploy Key installation — use `release-to-vibelab`
- PICO login or credential lifecycle operations — use `pico-auth-cli`
- Generic pico-cli discovery, setup, or diagnostics — use `pico-cli`

---

## 1. Resolve the Regional Executable

The Skill name is region-independent. Never infer an executable from a regional suffix. Inspect the
active catalog:

```bash
pico-cli tool list --format json
```

Find `toolId: "pico-release"`. The top-level `region`, `onPath`, and that entry's `command` are
authoritative. Keep the catalog-selected region for every call. If the entry is absent or
unavailable, preserve the reported compatibility action and do not switch regions. If it is not installed, guide the user to
run `pico-cli setup`.

When the entry is `ready` and `onPath` is `true`, run its exact `command` directly. The current CN
catalog returns:

```bash
pico-release-cli-cn <args...>
```

Do not derive that name from the Skill name or a region suffix. Only when `onPath` is `false`, or
the exact catalog command fails with `command not found`, use:

```bash
pico-cli tool exec pico-release <args...>
```

`pico-cli tool which pico-release --format json` is for path diagnostics, not primary execution. Do
not switch region or use another region's command. For explicit managed CLI maintenance, use
`pico-cli tool update`. Root `pico-cli update` refreshes activated managed CLIs only after it
successfully installs a replacement CLI, and `pico-cli cleanup` removes them.

All subsequent examples use `<release-command>` for the exact catalog-selected command.
For a PATH fallback, replace it with `pico-cli tool exec pico-release` and keep the arguments.
Use Auth and Release in the same region. Installed regional packages have their region fixed;
environment variables do not switch it. ROW/US preview links use
`https://developer-global.picoxr.com`, including when the API endpoint is explicitly overridden.
Always return the CLI's complete preview URL.

---

## 2. Core Rules for Agent Execution (Mandatory)

1. **Always Pass `--json`**:
   - Every lifecycle command executed by an Agent MUST include `--json`. Help and version probes produce text; parse JSON only for lifecycle commands.
   - On success (exit code `0`), `stdout` emits a JSON line: `{"ok":true,"data":...}`. JSON mode suppresses progress output.
   - On failure (non-zero exit code), `stderr` emits a single JSON line: `{"ok":false,"error":{"code":"...","message":"...","action":"...","details":{...}}}`.
2. **Never Blindly Retry `WRITE_OUTCOME_UNKNOWN` (Exit Code `5`)**:
   - `GET` requests use bounded retries on temporary network failures or HTTP `408`, `429`, or `5xx`. In ROW/US, reads also recognize temporary backend errors, including code `10000`.
   - `POST` writes (first-time `add`, `commit`, `push`) **never auto-retry** on temporary transport or backend failures (except one retry after credential refresh on HTTP `401`).
   - When first-time `add`, `commit` or `push` returns exit code `5`, run `<release-command> --json state [app_id]` first and reconcile server state before retrying. If initial creation returned no app ID, inspect VibeLab or contact the maintainer before retrying `add`.
   - For a known ROW/US application, `details.write_outcome: committed` requires the server draft to match every submitted content field, version identity, update type, and release channel. Inspect the restored draft before proceeding. Incomplete or mismatched readbacks remain `unknown` with `retryable: false`.
   - Initial creation may return `candidate_app_ids` as discovery hints. Never bind by name alone or interpret an empty candidate list as proof that creation failed.
   - If `push --wait` fails after submission, preserve `details.submitted: true`, `app_id`, `version_id`, `draft`, and `submission`; continue with `state --watch` instead of repeating `push`.
3. **Repository Visibility Policy (`repo_visibility`) & CN/ROW Deploy Keys**:
   - **US region**: Only `public` repositories are allowed. Non-interactive `init` prefills `build.repo_visibility: "public"` (interactive `init` offers `Public` only), and `add`, `commit`, and `push` reject `build.repo_visibility: private` locally with `CONFIG_INVALID` (exit code `2`) before any authentication, upload, or backend request.
   - **CN and ROW regions**: Both `public` and `private` repositories are supported. When `build.repo_visibility` is `private`, `add` and `commit` fetch the read-only SSH Deploy Key and return `deploy_key: { repo_url, title, public_key, settings_url }` in `data`.
   - Treat `public_key` as transient installation input: write it to a restrictive temporary file, pass that file directly to `gh repo deploy-key add`, and remove it during cleanup. Never print, attach, or relay the complete key.
   - Before `push` for a CN/ROW private repository, verify through GitHub's REST response that the matching fingerprint exists with `read_only === true`. Report only repository identifier, fingerprint, read-only state, and installation or reuse status.
4. **Web Preview & Agreement Confirmation Between `commit` and `push`**:
   - `commit` saves the cloud draft and returns `data.preview_url`.
   - Present the exact `data.preview_url` after `commit` and **before `push`** so the user can preview or edit the draft. Explicitly remind the user to check the agreement checkbox on the page before submission. Preserve every returned query parameter; never construct a fallback URL.
   - ROW/US preview links include `from=cli&update_type=<0|1|2>`; keep the actual returned value.
   - `push` submits the committed draft without re-saving it, so web preview edits are preserved.
5. **Switching Update Types Requires User Confirmation + `--yes`**:
   - `commit` auto-routes Info Update versus Version Update. If an editable draft of the other type exists, the CLI must delete and replace that conflicting draft.
   - In JSON/non-TTY mode, a conflicting draft without `--yes` aborts with exit code `2` (`ARGUMENT_INVALID`). Stop and obtain explicit user confirmation before rerunning `commit` with `--yes`. Never add `--yes` preemptively.
6. **Authentication & Secret Hygiene**:
   - The CLI consumes the existing local login state and does not provide `login` or `logout` subcommands. If authentication fails, report sanitized `error.code`, `error.message`, and `error.action`, then complete the indicated recovery through `pico-auth-cli` before retrying. Standard authentication uses `pico-cli auth status --format json` and, when needed, `pico-cli auth login --no-wait --format json`; follow the provider Skill for pending-flow recovery and regional rules.
   - Never print tokens, private keys, or authorization headers to logs.
7. **Commit `vibelab.yaml`; Ignore `.vibelab/` and Root Publishing `assets/`**:
   - `vibelab.yaml` is release source and MUST be committed. Never add it to `.gitignore`.
   - `.vibelab/` is local state and remains ignored.
   - Root `assets/` is a local publishing workspace and MUST be ignored and absent from the Git
     index. This does not apply to application build inputs such as `app/src/main/assets/`.

---

## 3. Command Reference (Git-like Five-Command Model)

### Global Options & Environment Variables

| CLI Flag           | Environment Variable | Description                                                                                                    |
| :----------------- | :------------------- | :------------------------------------------------------------------------------------------------------------- |
| `--json`           | -                    | Output structured JSON (`{ ok, data }` on `stdout`, `{ ok, error }` on `stderr`); disables interactive prompts |
| `-y, --yes`        | -                    | Skip confirmation when `commit` must replace a conflicting draft in JSON/non-TTY mode                          |
| `--ppe-env <lane>` | `VIBELAB_PPE_ENV`    | Inject PPE headers for an explicitly selected test lane; never infer a lane                                    |

> When `[app_id]` or `--app <app_id>` is omitted, the CLI prioritizes `app.id` in `vibelab.yaml` and falls back to
> `.vibelab/state.json` in the current working directory.

### Five Core Commands

| Command                                                                                   | Git analogy              | Contract                                                                                                                                                                                                                                                                                                                                                                                                     |
| :---------------------------------------------------------------------------------------- | :----------------------- | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `<release-command> init [--from-app <app_id>] [--force]`                                  | `git init` / `git clone` | Create the local template and `.gitignore` entry (prefilling `build.repo_visibility: "public"` in US); with `--from-app`, pull the remote editing or online version, write `app.id` and retained `uri:` asset references, and initialize local state.                                                                                                                                                        |
| `<release-command> add`                                                                   | `git add`                | Validate schema, assets, and local Git state; first release permits a missing HEAD and does not verify a remote push; reject `build.repo_visibility: private` in US or return a private-repository Deploy Key in CN/ROW; when no app ID exists, create the initial cloud draft and persist `app.id`.                                                                                                         |
| `<release-command> commit [--app <app_id>]`                                               | `git commit`             | Update the linked cloud draft, upload changed assets with SHA-256 caching, update local state, and return `preview_url` plus the agreement notice.                                                                                                                                                                                                                                                           |
| `<release-command> push [--wait] [--interval 10s] [--timeout 30m]`                        | `git push`               | Submit the committed draft without overwriting web preview edits; block when the draft has not been committed. With `--wait`, poll every `--interval` until a terminal build/review result.                                                                                                                                                                                                                  |
| `<release-command> state [app_id] [--watch] [--interval 10s] [--timeout 30m] [--pending]` | `git status`             | Aggregate app detail, version history, `editing_version.review_records`, `editing_version.rejection_issues`, and `next_action`. In ROW/US, `state` synchronizes the currently bound workspace draft/review state without inferring commit from a SHA alone. Fetch `pending_version` with `use_pending_info=true` for pending Info Update or `--pending`; `--watch` polls while in Review or BuildValidating. |

`init --from-app` restores the remote draft with `committed: false`. Run `add` and `commit`
before `push`, even when the imported draft already contains a real commit SHA. A `state` query
does not establish that a local `commit` succeeded. CN local validation failures avoid leaving a
newly created empty `.vibelab/` directory; ROW/US failed `init` likewise leaves no new empty directory.

Draft saves automatically include CLI source and Release CLI version metadata. The CLI also
attempts `pico-cli --version` with a two-second timeout and includes that version when available.
An unavailable `pico-cli` does not block saving; no manual metadata configuration is needed.

### How `add` and `commit` Route Draft Operations

| Local and remote state                                                             | Result                                      | Behavior                                                                                                                                                       |
| :--------------------------------------------------------------------------------- | :------------------------------------------ | :------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `add`: no `app.id` in config or local state                                        | `created_draft: true`                       | Upload assets, create the initial cloud draft, persist IDs to config and state, and return `app_id`, `version_id`, and `preview_url`.                          |
| `add`: `app.id` is already present                                                 | `created_draft: false`                      | Validate inputs and synchronize local state without creating a duplicate draft.                                                                                |
| `commit`: no `app.id` in config or local state                                     | `STATE_MISSING` (exit code `7`)             | Do not create an app; run `add` first.                                                                                                                         |
| `commit`: never-online app with editable Draft, ReviewFail, or BuildFailed version | `mode: "version_update"`                    | Update the initial draft created by `add` with the final commit SHA.                                                                                           |
| `commit`: online app with matching version name and no changed explicit SHA        | `mode: "info_update"`                       | Save metadata/assets as Info Update (`update_type=1`), inheriting `repo_url`, `version_name`, and `commit_sha` from the online version without a code rebuild. |
| `commit`: online/offline app with changed version name or explicit SHA             | `mode: "version_create"`                    | Save a Version Update (`update_type=2`) that triggers a new build.                                                                                             |
| `commit`: existing editable draft of the same update type                          | `mode: "version_update"`                    | Overwrite the existing editing version.                                                                                                                        |
| `commit`: existing editable draft of another update type                           | `mode: "info_update"` or `"version_create"` | After explicit confirmation and `--yes`, replace the conflicting draft and report `replaced_version_id`.                                                       |

---

## 4. `vibelab.yaml` Schema & Asset Specifications

### Configuration Schema

Fill the empty metadata, version, build and asset fields in the commented YAML template emitted
by non-interactive `init` with confirmed values (US prefills `build.repo_visibility: "public"`). Its comments describe required fields, limits,
and preset choices. Complete the required values before `add`.

Application IDs in `app.id`, `--from-app`, `--app`, and positional arguments must be positive
decimal integers. Zero, negative values, fractions, and nonnumeric values are rejected locally
before server requests. For ROW/US `add`, inspect the complete validation issue list: configuration
fields, referenced local assets, and Git commit checks are collected in one pass. Fix them together
before retrying.

An explicit `build.commit_sha` must be exactly 40 hexadecimal characters and must not be all zeros.
Omit it to resolve local Git HEAD. Initial `add` can allocate a draft before a commit exists; the
CLI may use an internal placeholder for that allocation only. Never write the placeholder into
configuration. Create and push a real Git commit before `commit` or `push`.

```yaml
app:
  id: '1001' # Optional positive integer App ID; `add` or `init --from-app` writes it in place
  name: My Vibe App # Required, trimmed 1-50 chars
  slogan: One-line summary # Required, trimmed 1-80 chars
  description: Full description # Required, trimmed 1-1000 chars
  tags: [] # Required: exactly 1 server preset key from the table; populate before add
  category: game # Required: game | application
  icon: assets/icon.png # Required: local file path or uri:<remote_uri>
  landscape: assets/landscape.png # Required: local file path or uri:<remote_uri>
  detail_images: # CLI allows 1-7 items; release-to-vibelab targets 4-6, local file path or uri:<remote_uri>
    - assets/detail-1.png
    - assets/detail-2.png
    - assets/detail-3.png
    - assets/detail-4.png
    - assets/detail-5.png
  videos: # Optional: 0-3 items (defaults to [])
    - file: assets/demo.mp4
      cover: assets/demo-cover.png
version:
  name: 1.0.0 # Required, trimmed 1-50 chars
  notes: Initial release notes # Required, trimmed 1-1000 chars
build:
  repo_url: https://github.com/owner/repo # Required: must match https://github.com/<owner>/<repo>(.git)
  repo_visibility: public # Required: public only in US (private is rejected); public | private in CN/ROW
  commit_sha: 0123456789abcdef0123456789abcdef01234567 # Optional: exactly 40 hex chars, not all zeros; falls back to local `git rev-parse HEAD` when omitted
  tech_stack: unity # Required: preset (`android_spatial` | `unity` | `ue` | `godot`) or custom string (<= 20 chars)
  ai_tool: Trae CLI # Required: preset (`Claude Code` | `Codex CLI` | `Cursor` | `GitHub Copilot` | `Trae CLI`) or custom string (<= 20 chars)
  ai_model: doubao-seed # Required, non-empty string
  features: # Required, at least 1 item:
    - hand_tracking #   body_tracking | hand_tracking | eye_tracking | expression_simulation |
      #   avatar | mixed_reality | mixed_reality_capture | controller_support | none
      #   Note: `none` is mutually exclusive with all other features
  teammates: [] # Optional: 0-3 unique strings, each <= 20 chars
```

### Content Tag Selection

`app.tags` contains exactly one server preset key, not a display label. The selected CLI trims and
deduplicates identical keys, then requires exactly one distinct valid key. Empty arrays, display
labels, custom values or multiple distinct tags fail validation. Do not rely on deduplication to
justify generating several choices. `tags: []` above is an incomplete initialization template;
populate it before `add` from this table:

| Config key                                        | ROW/US display label |
| ------------------------------------------------- | -------------------- |
| `vibelab_server_vibe_app_tag_utility`             | Utilities            |
| `vibelab_server_vibe_app_tag_productivity`        | Productivity         |
| `vibelab_server_vibe_app_tag_education`           | Education            |
| `vibelab_server_vibe_app_tag_social_lifestyle`    | Social & lifestyle   |
| `vibelab_server_vibe_app_tag_media_entertainment` | Entertainment        |
| `vibelab_server_vibe_app_tag_strategy`            | Strategy             |
| `vibelab_server_vibe_app_tag_role_playing`        | Role-playing         |
| `vibelab_server_vibe_app_tag_casual_puzzle`       | Casual & puzzle      |
| `vibelab_server_vibe_app_tag_action_shooter`      | Action & shooter     |
| `vibelab_server_vibe_app_tag_competitive`         | Competitive          |
| `vibelab_server_all_apps_type_other`              | Other                |

Display localized Chinese labels for CN and the table's English labels for ROW/US, as the selected
CLI's interactive `init` does; write the corresponding key to YAML. Do not show raw server keys as
the user's category choices. Prefer the closest specific category; use Other only when no specific
category fits. `add` warns for Other; it remains a valid key, not an automatic validation failure.

Migrate older local configurations from labels to their verified corresponding keys before any
write. CN `init --from-app` recognizes historical Chinese labels and converts them to keys.
ROW/US imports retain the first valid key and fall back to `vibelab_server_all_apps_type_other`
when none matches. Review this imported selection before the next write; an import fallback does
not prove Other matches the application's content. Preserve the user's category intent and report
unrecognized legacy values instead of inventing a mapping.

`push` also validates local configuration: stale label/custom/multiple-tag values can fail with
`CONFIG_INVALID` before submission. This is not a draft re-save. Do not run `commit` merely to
repair tag validation after web preview; reconcile trusted IDs/state and the approved key choice.
If actual validation conflicts with this table, request the authoritative preset list and stop
rather than guessing. Do not silently upgrade the CLI or switch region to obtain a preset.

### CN optional contact and reviewer metadata

CN accepts two optional fields under `version`:

- `contact_email`: trimmed; empty or a valid email address; at most 155 UTF-8 bytes.
- `review_notes`: at most 1,000 Unicode characters; preserve newlines.

Omitting either field preserves the cloud value; an explicit empty string `""` clears it. `commit`
persists these fields and `init --from-app` reads them back. They are metadata-only Info Update
inputs when version name and source SHA stay unchanged. Keep them absent unless the user requests
or supplies them; never invent a contact address or put real credentials into reviewer notes.
ROW/US does not expose these fields: do not copy CN-only keys there or claim their persistence.

```yaml
version:
  contact_email: creator@example.com
  review_notes: |
    Open the home screen and follow the main flow.
```

### Asset Validation Rules

| Asset Type       | Config Path           | Kind  | Allowed Formats           | Exact Dimensions | Max Size            | Count        |
| :--------------- | :-------------------- | :---- | :------------------------ | :--------------- | :------------------ | :----------- |
| App Icon         | `app.icon`            | Image | `.jpg` / `.jpeg` / `.png` | `1024x1024`      | `4 MB`              | 1 (required) |
| Landscape Poster | `app.landscape`       | Image | `.jpg` / `.jpeg` / `.png` | `2560x1440`      | `5 MB`              | 1 (required) |
| Detail Images    | `app.detail_images[]` | Image | `.jpg` / `.jpeg` / `.png` | `2560x1440`      | `5 MB`              | `1-7`        |
| Video File       | `app.videos[].file`   | Video | `.mp4`                    | Any              | `> 0 MB, <= 500 MB` | `0-3`        |
| Video Cover      | `app.videos[].cover`  | Image | `.jpg` / `.jpeg` / `.png` | `2560x1440`      | `5 MB`              | 1 per video  |

- **Local MP4 files**: A `.mp4` extension and valid size are insufficient; the file must pass the CLI's MP4 header check. Renaming another file to `.mp4` does not make it valid.
- **Remote Asset Prefix (`uri:`)**: Values starting with `uri:` (e.g., `uri:vibe-lab/icon.png`, generated by `<release-command> init --from-app`) bypass local file validation and upload, preserving the existing remote URI. Replace with a local path to upload a new file.
- **Local State & Upload Cache**:
  - `.vibelab/state.json`: Stores `app_id`, `version_id`, `update_type`, `drafts`, and resolved `assets` URIs. Never stores credentials.
  - `.vibelab/cache.json`: Maps local file SHA-256 hashes to ImageX URIs within the selected regional service configuration; another scope uploads them again.

---

## 5. Standard End-to-End Workflows (Unified Five-Step Flow)

### Workflow 1: First-Time App Creation & Review Submission

1. Initialize local configuration: `<release-command> --json init`.
2. Edit `vibelab.yaml` and prepare assets.
3. Run `<release-command> --json add`. Require `data.valid === true` and, on first release, `data.created_draft === true`; verify that `app.id` was written to `vibelab.yaml`. For a CN/ROW private repository, preserve and install the returned Deploy Key before submission (US requires `build.repo_visibility: public`).
   A first-release `add` may report the expected missing-HEAD or dirty-worktree warning; it does not
   verify that any commit exists on the GitHub remote.
4. Explicitly stage the updated `vibelab.yaml`, confirm it is in the Git index, then commit and push
   the source to GitHub. Never stage the root publishing `assets/` directory.
5. Run `<release-command> --json commit`. Require `data.mode === "version_update"` for the initial draft, preserve durable IDs and the exact `data.preview_url`, then ask the user to preview/edit the draft and confirm the agreements.
6. After confirmation, run `<release-command> --json push`, or add `--wait --interval 10s --timeout 30m` for bounded observation. Do not run `commit` again after web edits.
7. Inspect later progress with `<release-command> --json state [app_id] [--watch]` without resubmitting.

### Workflow 2: Update an Existing App

1. If local state is absent, run `<release-command> --json init --from-app <app_id> --force` after overwrite approval.
2. For metadata/assets only, keep the online version name and commit SHA; for a new build, push code and change version name and/or commit SHA.
3. Run the same `add -> commit -> preview/confirm -> push -> state` sequence. `add` synchronizes state from `app.id`; `commit` chooses Info Update, Version Update, or in-place draft overwrite.
4. If `commit` reports an update-type conflict, explain which draft would be replaced, obtain explicit user approval, then rerun once with `--yes`.

### Workflow 3: Resubmit an Editable Draft

When `state` reports Draft (1), ReviewFail (3), or BuildFailed (6):

1. Inspect `editing_version.rejection_issues` and `next_action`.
2. Fix metadata, assets, or code.
3. Run `add -> commit`, present the returned preview URL for confirmation, then run `push` or `push --wait`.

---

## 6. Exit Codes & Error Handling Matrix

| Exit Code | Error Code (`error.code`)              | Meaning                                                                                                           | Agent recovery action                                                                                                                |
| :-------: | :------------------------------------- | :---------------------------------------------------------------------------------------------------------------- | :----------------------------------------------------------------------------------------------------------------------------------- |
|    `0`    | -                                      | Success                                                                                                           | Parse `data` from the single JSON object on stdout.                                                                                  |
|    `1`    | `UNKNOWN` / `PROTOCOL_ERROR`           | Unexpected runtime error or malformed API response                                                                | Preserve the reported action and verify CLI/backend compatibility.                                                                   |
|    `2`    | `ARGUMENT_INVALID` / `CONFIG_INVALID`  | Invalid flags/config/assets or missing `--yes` for conflicting-draft replacement                                  | Inspect sanitized `error.details.issues` or `error.message`, fix inputs, and rerun `add`; obtain confirmation before `commit --yes`. |
|    `3`    | `NOT_LOGGED_IN` / auth errors          | Missing, pending, expired, rejected, or inaccessible Auth state                                                   | Follow the catalog-selected Auth Skill; preserve pending requests and diagnose store access before recovery.                         |
|    `4`    | `NETWORK_TEMPORARY`                    | Read request failed after bounded retries                                                                         | Check connectivity after a read failure or auth-refresh network failure; retry the read.                                             |
|    `5`    | `WRITE_OUTCOME_UNKNOWN`                | A write encountered a temporary transport or backend error; inspect `details.write_outcome` and recovery evidence | Never retry blindly; run `state [app_id]` first.                                                                                     |
|    `6`    | `BUSINESS_REJECTED` / `INVALID_STATUS` | Backend returned a non-temporary rejection or the operation is invalid for the current state                      | Inspect sanitized `details.backend_code`, run `state [app_id]`, and follow `error.action` / `next_action`.                           |
|    `7`    | `STATE_MISSING` / `STATE_CONFLICT`     | Required app/version IDs are missing/corrupt or the selected draft conflicts                                      | Run `add` to allocate `app.id`, pass `--app <app_id>`, or reinitialize with `init --from-app`.                                       |
|    `8`    | `UPLOAD_FAILED`                        | Asset upload failed                                                                                               | Check network/assets and rerun `add` or `commit`; cached uploads are reused.                                                         |
|    `9`    | `REVIEW_REJECTED`                      | `push --wait` observed ReviewFail or BuildFailed                                                                  | Inspect sanitized `error.details.rejection_issues` and `state`, fix issues, then run `add -> commit -> push`.                        |
|   `10`    | `WAIT_TIMEOUT`                         | Review/build is still in progress at timeout                                                                      | Resume read-only observation with `state [app_id] --watch`.                                                                          |
|   `130`   | `USER_CANCELLED`                       | User declined confirmation                                                                                        | Stop and preserve current state.                                                                                                     |

## Verification

- Inspect the exit code and parsed JSON from the selected regional command.
- After `add`, verify the durable app ID; after `commit`, preserve the exact preview URL.
- After submission, distinguish acceptance from later build/review completion using `state`.
- Reconcile uncertain writes with server state before another write.
