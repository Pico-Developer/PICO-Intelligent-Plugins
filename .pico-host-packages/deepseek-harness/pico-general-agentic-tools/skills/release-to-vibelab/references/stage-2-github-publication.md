### Prepare and publish GitHub source

GitHub API authentication and Git transport are separate gates for both public and private
repositories. The API gate uses `gh`; the transport gate uses the selected Git remote protocol. A
public repository still requires authenticated write access. Public skips the later Deploy Key
stage; private requires a verified read-only key. Resolve and record the intended target branch without assuming `main`: use an explicitly approved
branch, otherwise the configured `origin` upstream target, otherwise the current local branch. The first successful push creates a missing remote branch; prior existence is not a gate.
A first release does not require a local commit at this checkpoint. For an existing
linked app, preserve the selected full source SHA and update intent. Read and normalize an existing
`origin` without credentials. Never silently replace or rewrite an existing `origin`; stop for
approval when it identifies another owner or repository.

Inspect the intended repository before creation:

```bash
gh repo view <owner>/<repository> --json nameWithOwner,url,visibility,defaultBranchRef
```

Only an explicit `NOT_FOUND` result proves that creation is appropriate. Authentication,
authorization, network, protocol, or malformed-response failures are not absence and must stop the
flow. For an existing repository, preserve its observed visibility and do not propose changing it
merely to simplify publication. If no repository exists, ask whether the source has a
confidentiality requirement. When it does not, recommend `public` because it avoids Deploy Key
setup; when it does, recommend `private`. A recommendation is not consent: create the repository
only after the user explicitly approves owner, name, and `public` or `private` visibility.

The visibility question must explain source-disclosure risk, not only build mechanics:

- `Public`: it may be marked as recommended. State that anyone can view the repository, it is
  suitable when the source, publishing assets, and third-party licenses permit public
  distribution, and no Deploy Key is required.
- `Private`: tell the user to choose it for non-public source, proprietary or confidential
  information, restricted assets, or uncertainty about whether the project may be public. State
  that VibeLab requires a verified read-only Deploy Key.

The Private option description must include both the confidentiality criteria and the Deploy Key
requirement. Never infer permission to publish from project contents or choose visibility on the
user's behalf.

In the US region, VibeLab accepts only public repositories: the Release Provider rejects
`build.repo_visibility: private` with `CONFIG_INVALID`. Skip Stage 3 (Deploy Key). For a new
repository, offer only `Public` and state the source-disclosure risk. When an existing US
repository is observed to be `private`, never change its visibility silently or switch region to
bypass the limit: explain the US public-only requirement and source-disclosure risk, and ask the
user whether they explicitly authorize making the repository public. Only after explicit user
confirmation, run:

```bash
gh repo edit <owner>/<repository> --visibility public --accept-visibility-change-consequences
```

Then repeat `gh repo view <owner>/<repository> --json nameWithOwner,url,visibility,defaultBranchRef`
and require `visibility === "PUBLIC"` before continuing. If the user declines or the source must
stay private, stop and report the regional limit without modifying repository visibility.

```bash
gh repo create <owner>/<repository> --source=. --private --remote=origin
gh repo create <owner>/<repository> --source=. --public --remote=origin
```

Do not combine repository creation and source upload with `--push`; keep creation, transport
verification, push, and readback as separate auditable stages. After creation, repeat `gh repo view`
and require the returned identity and visibility to equal the approved values. Re-read `origin` and
require it to identify that same credential-free repository.

Write the canonical credential-free repository URL without a `.git` suffix and the observed
visibility to `vibelab.yaml`. Keep `build.commit_sha` omitted through first-release `add` and the
single source commit; Release `commit` resolves the final local `HEAD`. Never write a SHA
into the commit it identifies, or set an empty or synthetic placeholder. For an existing linked
app, preserve any explicit source pin and the metadata-versus-code update intent; this optimization
does not change the existing-app SHA selection policy.

Fix the first-release classification before `add`; preserve its initial-draft proof across
corrections and resume using `publishing-metadata.md`. IDs written by `add` do not make it a later
release. Before the first Release write, show the pre-add
publishing review from `publishing-metadata.md`: include every user-supplied and AI-generated field,
asset, repository identity, platform result, selected region, required language, runtime-language
evidence, and application-identity evidence. For each selected asset, show the plain-language origin
from that reference and ask the user to confirm that it is suitable for this release. Do not add
origin fields to `vibelab.yaml`, require Git-SHA or APK-hash binding, or make an unknown source an
automatic blocker. On a first release, app ID, version ID, and the one final post-`add` Commit ID
are still pending at this checkpoint. There is no preliminary source commit to approve.
Block Release `add` when the application name does not match the built/installed app, when runtime
and publishing language do not match the selected region, or when selected images are exact or
visual near-duplicates. A machine-invalid icon also blocks `add` until the user supplies or
explicitly authorizes preparation of a compliant review file and validation passes. For an icon with
only a manual-review risk, do not alter it to hide the risk: continue with the exact reviewed file
only after the user explicitly accepts the stated rejection risk. Continue only after explicit
approval.

Before staging, pass the redaction reference's mandatory `.pico-env.json` and root publishing
`assets/` ignore gates without reading `.pico-env.json` contents, then run repository content
screening across the approved commit paths. Review likely personal or development API keys,
credentials, private-key material, credential-bearing URLs, and politically sensitive content. Consolidate findings without
showing matched values. When a finding is not safely ignored, obtain the user's decision before
editing `.gitignore`, changing the Git index, retaining the file, or continuing. Never silently
modify or silently allow a finding. Confirmed real secrets must be excluded; acceptance applies only to verified non-secret concerns. `vibelab.yaml` is not eligible for the ignore option; repair any
unsafe content inside it instead.

Run [submission tree checks](submission-tree-check.md) against the index and selected commit before each source push; for public repositories also follow the [source path gate](source-build-readiness.md#public-source-path-gate).

After the screening decision, require `git ls-files -- assets` to return no paths. For a first
release, do not create or push a preliminary Git commit before `add`. Defer staging until `add`
has written `app.id` and its result has been reconciled, so the source and final configuration enter
one commit together. For an existing linked app, retain the selected source commit/push before
Release `add`; do not apply the first-release omission of an explicit SHA to an existing source pin.

A host IDE or editor may inject an askpass proxy (`GIT_ASKPASS`, `SSH_ASKPASS`,
`VSCODE_GIT_ASKPASS_*`, `VSCODE_GIT_IPC_HANDLE`) that hijacks Git authentication. This affects both
public and private repository writes. Classify `origin` before any network Git command:

- For HTTPS remotes on `github.com`, clear the injected askpass variables and run every read-only
  transport check, push, retry inspection, and remote-SHA readback through the same process-scoped
  `gh` credential helper. Do not run `gh auth setup-git` by default or otherwise persistently mutate
  the user's Git configuration. It is an optional repair only after explicit user authorization.
- For SSH remotes, do not inject an HTTPS credential helper and do not silently rewrite the remote
  to HTTPS. Perform the same read-only transport, push, and SHA gates through SSH; report SSH key or
  host-verification failures as SSH transport failures.
- Reject unsupported or ambiguous remote protocols instead of guessing.

Prefer a process API with an argument array and a child environment that removes the askpass
variables on macOS and Windows. The following POSIX form illustrates the required HTTPS semantics;
it is not permission to rely on shell quoting where a process API is available:

```bash
unset GIT_ASKPASS SSH_ASKPASS VSCODE_GIT_ASKPASS_NODE VSCODE_GIT_ASKPASS_MAIN \
  VSCODE_GIT_ASKPASS_EXTRA_ARGS VSCODE_GIT_IPC_HANDLE
git -c credential.helper= -c credential.helper='!gh auth git-credential' -c core.askPass= \
  ls-remote origin
git -c credential.helper= -c credential.helper='!gh auth git-credential' -c core.askPass= \
  push -u origin "HEAD:<target-branch>"
git -c credential.helper= -c credential.helper='!gh auth git-credential' -c core.askPass= \
  ls-remote origin "refs/heads/<target-branch>"
```

Run the read-only transport check before Release `add` and the first push after repository creation
or selection. A new empty repository may return no refs with exit status zero; that proves read
transport readiness, not authenticated write access or a pushed source SHA. Only the later successful
push plus remote readback establishes source readiness. Capture each command's status and bounded
output independently. Never pipe a Git, `gh`, or Release command whose
result controls the workflow, and never append another command before capturing its exit status.
Run the command through a process API that returns the status separately, or follow the redaction
reference's POSIX shell or PowerShell capture pattern. Do not recover it through Bash-only `PIPESTATUS`,
zsh-only `pipestatus`, `$?` after a pipeline, or delayed
PowerShell `$LASTEXITCODE`.

After each push, parse the independently captured `ls-remote` output and require exactly the expected
`refs/heads/<target-branch>` entry. Require the full 40-character local and remote SHAs to match
exactly. Use `push -u` to retain the selected `origin` target, including differently named local/remote branches. A zero push status without that readback is insufficient. An exit code such as 128 is a
generic `GIT_TRANSPORT_FAILED` result, not proof of a missing credential helper. Preserve the real
exit code and only attach a bounded, redacted `inferredCategory` when stderr evidence supports it;
classify authentication, authorization, network, remote-not-found, remote-conflict, SSH, and SHA
mismatch separately. Retry only a clearly transient network failure.

Before first-release `add`, require approved publishing intent, content screening, verified repository identity/visibility, and protocol-specific read
transport readiness. With `build.commit_sha` omitted, `add` may use an older local HEAD or a missing HEAD; its missing-HEAD and dirty-worktree
warnings are expected here. Require the selected Provider to support this draft-first contract; an incompatible Provider is a blocker, not a reason to
insert an automatic preliminary push. It allocates an uncommitted cloud draft, not a submitted build. The CLI owns any provisional draft SHA; never
treat that provisional value as the final release SHA or copy it into `vibelab.yaml`. Do not fabricate a placeholder or use a preliminary commit to
satisfy this draft-creation step. Only these missing-HEAD and dirty-worktree warnings are expected; every other schema, asset, authentication,
repository, or build-readiness failure remains a blocker. The local APK and source-build readiness gates above still apply. Before `add`, validate the
approved working-tree build inputs, including prebuilt assets intended for the combined commit; after that commit, verify all required local modules
and artifacts are tracked. If any build input changes, repeat the maintained package validation and apply the source-build readiness
reuse/invalidation rules; repeat isolated-resolution checks only when that evidence is invalidated before source publication.

For an existing linked app, retain the pre-`add` source gate: require a real full 40-character `git rev-parse --verify HEAD` and guarded matching
readback of the selected source revision. When `build.commit_sha` is explicit, it must identify that selected pushed revision; otherwise use HEAD.
Preserve metadata-only versus new-build intent. Do not replace an existing metadata-only online SHA pin with current HEAD merely to apply the
first-release optimization.

Run Release `add` after the applicable first-release or existing-app gates:

```bash
<pico-release-cli> --json add
```

For the first allocation, require `data.valid === true`, `data.created_draft === true`, and non-empty app/version IDs. Re-read `vibelab.yaml` and
require its new `app.id` to equal `data.app_id`; require matching state IDs. A same-ID revalidation returns `created_draft: false`; retain the
initial-draft proof rather than requiring creation again. Stop on absent/conflicting IDs; preserve any returned `data.deploy_key` for Stage 3.

Read the post-add reconciliation in `publishing-metadata.md` before the first-release Git commit. Require no unexpected tracked mutation from `add`;
reconcile IDs, repository, and the semantic diff against the approved intent. An expected app-ID write-back is not a new content approval. If the diff
is non-empty, obtain approval only for the exact changed values and finish corrections before staging. Rerun `add` with the same trusted app ID only
when corrected validation inputs require it. Do not rerun `add` merely because the later source commit advanced `HEAD`.

`app.id` is the remote publication identity written to `vibelab.yaml`; it is not an APK input. An expected `app.id` write-back does not require rebuilding the APK or recapturing media. Rebuild only when application source code or actual build inputs change, then recheck the APK, icon and affected media. Do not repeat `add` solely for its expected ID write-back; use same-ID revalidation only for corrected Provider validation inputs.

For a first release, stage only approved paths, never root `assets/`, and explicitly run `git add -- vibelab.yaml`; require `git ls-files
--error-unmatch -- vibelab.yaml` to succeed. Create one ordinary Git commit containing the approved source and updated `vibelab.yaml`, including
`app.id`. Do not amend or rewrite existing history. For public repositories, pass the source path
checker on this exact commit before pushing. Push it through the same protocol-appropriate guarded transport, then verify the complete
40-character local SHA equals the target remote ref. This post-`add` SHA is the final effective Commit ID that Release `commit` binds to the initial
draft; keep `build.commit_sha` omitted. The normal first-release path has one Git commit/push, not one before and one after `add`. If push fails,
preserve the linked app and draft, reconcile the remote, and resume that same push; do not allocate another app, force-push, or delete state. If push
succeeds but remote readback fails or mismatches, stop before Stage 3 and Release `commit`. Inspect whether the exact reviewed commit is already
remote; reuse it when verified instead of creating another commit or blindly pushing again.

For an existing app that already had a trusted `app.id`, require `data.valid === true`, require its app ID to match the trusted local ID, and preserve
any returned `data.deploy_key` for Stage 3. Its pre-`add` source commit remains authoritative; do not add a second commit for unchanged config. If an
approved correction changes tracked content after a source push, commit/push the correction, verify its selected full remote SHA, and rerun `add` only
for changed validation inputs. One Git commit/push is the normal-path optimization, not a promise to skip required recovery or corrections.

### Publish the APK to GitHub Releases (US region)

When the active catalog region is `us` and the release includes a new application build (a first
release or a version update), VibeLab reviewers download the packaged APK from the public
repository's GitHub Releases path (`https://github.com/<owner>/<repository>/releases`). Complete
this upload after the final source commit is pushed and verified, and before Release `commit` and
`push`:

1. Confirm the final release APK was built from the selected source tree with incremented
   `versionCode` and `versionName` on version updates (`V1.0.0` for a first release), and that its
   Manifest `android:versionName` exactly matches `version.name` in `vibelab.yaml`. Keep the APK
   file outside Git-tracked paths; upload it only as a GitHub Release asset.
2. Confirm the release APK is **non-debuggable** (`android:debuggable` must not be `true`) and
   **signed** (user-signed or debug-signed) so it can be installed and run on PICO emulators and
   headsets without mutating tracked Gradle signing configuration or committing any keystore:
   - Inspect the packaged `AndroidManifest.xml` of the final release APK with
     `apkanalyzer manifest print "<release.apk>"` (or
     `aapt2 dump xmltree "<release.apk>" --file AndroidManifest.xml` /
     `aapt2 dump badging "<release.apk>"`) and verify `<application>` does **not** set
     `android:debuggable="true"` (no `0xffffffff` for `android:debuggable` and no
     `application-debuggable` badging flag). Never substitute a `debug` build variant APK
     (such as `app-debug.apk` or a Unity Development Build) for a signed release APK; stop and
     rebuild a non-debuggable release APK if `android:debuggable="true"` is observed.
   - If the validated release APK is already signed (either with the user's own signing key or
     with the standard Android debug certificate, such as Unity's default `signingConfigs.debug`),
     verify it with `apksigner verify --print-certs`.
   - If the validated release APK is unsigned (for example, Android Spatial's
     `*-release-unsigned.apk`), copy it to a temporary path outside Git-tracked paths, sign the
     copy with the user's authorized signing key or the local Android debug keystore
     (`~/.android/debug.keystore`, alias `androiddebugkey`, store/key password `android`; generate
     it locally with `keytool` if absent) using Android SDK `apksigner sign`, and verify the output
     with `apksigner verify --print-certs`:

     ```bash
     apksigner sign \
       --ks "$HOME/.android/debug.keystore" \
       --ks-key-alias androiddebugkey \
       --ks-pass pass:android \
       --key-pass pass:android \
       --out "<release-signed.apk>" \
       "<release-unsigned.apk>"
     apksigner verify --print-certs "<release-signed.apk>"
     ```

   - **Signer continuity on version updates** (applies to both the already-signed path and the
     temporarily-signed path above): on a first release, either a user-signed or debug-signed
     release APK is acceptable. On a **version update**, when a prior GitHub Release with a `.apk`
     asset exists in the repository, download that prior release's `.apk` to a temporary path
     outside the repository, inspect its signer certificate digest(s) with
     `apksigner verify --print-certs`, and compare them against the candidate APK before uploading
     (remove the temporary prior `.apk` in cleanup). Require matching signer certificate digest(s)
     or a verified compatible signing-key rotation lineage. If the signer differs without
     compatible rotation, stop before `gh release create`, explain that existing installations will
     fail in-place update (`INSTALL_FAILED_UPDATE_INCOMPATIBLE`), and ask the user to either
     re-sign with the matching key / compatible rotation or explicitly accept the reinstall impact.
   - Never upload an unsigned or debuggable APK to US GitHub Releases, never commit a keystore or
     APK into Git, and do not edit tracked Gradle files to hardcode custom release signing.
3. Confirm the repository is `PUBLIC` and the final pushed 40-character Commit ID matches remote
   `ls-remote` readback.
4. Inspect whether a GitHub Release already exists for `<versionName>`:

   ```bash
   gh release view "<versionName>" --repo "<owner>/<repository>" --json tagName,name,url,assets
   ```

   Only an explicit `NOT_FOUND` result authorizes creating the release. If a release for that tag
   already exists, stop and ask the user before replacing assets or choosing a newer version.

5. Write the exact approved `version.notes` text from `vibelab.yaml` to a temporary UTF-8 file
   outside the repository, create the GitHub Release with default visibility/prerelease settings,
   upload the signed release APK, and remove temporary files in cleanup:

   ```bash
   gh release create "<versionName>" "<release.apk>" \
     --repo "<owner>/<repository>" \
     --target "<final-40-char-sha>" \
     --title "<versionName>" \
     --notes-file "<temporary-release-notes-file>"
   ```

   Required field alignment:
   - **Tag**: new tag equal to the APK's `versionName` (`version.name`).
   - **Release Title**: equal to `versionName`.
   - **Release notes**: identical to `version.notes` submitted to VibeLab.
   - **Asset**: the validated, non-debuggable, signed release `.apk` file (user-signed or debug-signed, verified with `apksigner verify`).
   - **Other options**: keep defaults (do not pass `--draft` or `--prerelease`).

6. Re-read `gh release view "<versionName>" --repo "<owner>/<repository>" --json tagName,name,url,assets`
   and require the returned `tagName` and `name` to equal `<versionName>` and the uploaded `.apk`
   asset to be present with size greater than zero before entering Stage 4. Include the verified
   GitHub Release URL and uploaded signed release APK filename in the final report.

Before every Release `commit`, recheck the selected full 40-character source SHA with guarded remote readback and require a clean tracked worktree;
stop on any missing or mismatched source evidence. The final commit must preserve the validated APK's build inputs; if those change, rebuild and
review. For a first release, use the final local `HEAD`, not the earlier `add` result or provisional draft SHA. Report durable IDs, repository,
visibility, final pushed Commit ID, and state agreement before leaving Stage 2. Remote SHA visibility is not proof that a cloud build worker has
cloned the source.
