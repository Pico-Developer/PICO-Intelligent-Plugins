# Submitted Git Tree and Release Outputs

The [official cloud packager requirements](https://developer-cn.picoxr.com/document/distribute/pico-vibelab-requirements/)
apply to Android Spatial and Unity. Run these checks at Stage 2 and before each source push. Media
format/count/duration belongs to the separate works-publication guidance, not this build contract.

## Select the actual source tree

Use the resolved publish root. It must equal the Git repository root and contain the Android
project's root settings. An application in `production/` inside another repository is not a valid
publish root. Within approved repository intent, initialize a missing local Git repository before
checking planned inputs; do not create a preliminary source commit or push.

The checker supports Python 3.9+. Python 3.9/3.10 use `tomli` for version-catalog parsing;
install [requirements-submission.txt](../scripts/requirements-submission.txt) in the local helper
environment. Python 3.11+ uses the standard-library TOML parser.

Run the bundled checker from the installed Skill directory:

```bash
python3 "<skill-dir>/scripts/Check-VibeLabSubmission.py" --project "<publish-root>" --platform spatial --worktree
python3 "<skill-dir>/scripts/Check-VibeLabSubmission.py" --project "<publish-root>" --platform spatial --index
python3 "<skill-dir>/scripts/Check-VibeLabSubmission.py" --project "<publish-root>" --platform spatial --revision "<selected-full-sha>"
```

Use `python` on Windows and `--platform unity` for exported Unity. `--worktree` inspects planned
tracked and non-ignored files before first-release `add`; `--index` checks exact staged blobs;
`--revision` checks the locked source commit without relying on checkout bytes. Require exit zero.
Missing wrappers, forbidden files, unresolved Git conflicts or a nested publish root block source
publication. Both platforms preserve `gradle/`; Spatial additionally submits both wrapper launchers
and the wrapper JAR. Ignore rules do not remove already tracked blobs.

The checker detects literal and version-catalog Application plugins. It parses the default
`gradle/libs.versions.toml` and catalogs imported with literal `from(files(...))` paths in root
settings, under each catalog's alias namespace; ordinary application TOML assets are excluded. Inspect evaluated Gradle
configuration for convention plugins, included builds or custom module routing; static detection
does not execute arbitrary Gradle logic. Require exactly one actual Application module. If this
cannot be established, report the unresolved build configuration instead of choosing an APK.
Confirmed secrets are excluded under the content-screening owner; a path/layout check is not a
complete credential scanner. Do not interpret an empty findings list as proof that all secrets
have been detected.

## Verify the current build separately from the submitted tree

After version, icon and resource preparation, run Spatial's `./gradlew assembleRelease` from the
repository root (Windows: `gradlew.bat assembleRelease`). Unity uses its matching bundled launcher
with `:launcher:assembleRelease`. Apply the source-readiness isolation/reuse rules to these tasks;
do not substitute `:app:assembleRelease` for Spatial's root verification.

Confirm that this prescribed build produces exactly one complete release APK that can be
installed independently. Unrelated local build artifacts do not block source publication.

Use the manifest printer on the verified current APK and pass its parsed package identity:

```bash
python3 "<skill-dir>/scripts/Check-VibeLabSubmission.py" --project "<publish-root>" --platform spatial --index --package-id "<parsed-apk-package>" --template-package "<observed-template-default>"
```

Pass each observed template default separately; do not invent a default from a generic `com.example`
prefix. On an existing-app update also pass `--previous-package` from the previous published APK.
Formal package identity is fixed before first submission and remains stable afterward. Preserve
template/history evidence in the consolidated review. A changed package needs explicit new-app
intent rather than being silently treated as an update.

The checker reports that cross-app package uniqueness requires platform evidence. Use an actual
Provider check or receipt when available; a local package string or scan of one user's apps cannot
prove global uniqueness. Keep that limit distinct from completed local validation.
