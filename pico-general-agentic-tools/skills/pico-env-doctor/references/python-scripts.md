# Python script readiness

Resolve the helper through its loaded Skill. Keep an existing verified interpreter or the
interpreter returned by that Skill's preparation receipt. A command named `python3`, `python`,
or `py` is usable only after it actually reports the required version; Windows Store aliases
are not interpreters. Do not treat a missing interpreter as a completed pre-pass.

When system Python is unavailable, use uv prepared by `pico-cli setup`. Resolve it in this
order: `UV_INSTALL_DIR` when explicitly set, the user's `.local/bin`, then PATH. This is the
same lookup as pico-cli's `resolveUvBin`. Verify the selected binary with `--version`.
If none works, use the actual setup/doctor dependency diagnostic to repair uv before invoking
the helper. Do not repeatedly suggest the same failed repair without inspecting its result.

Before bootstrapping, inherit the caller's and owning Skill's network/installation policy.
For offline work, add uv's `--offline`; for `--no-install`, installation-policy deny, or an
owning instruction to never install Python, also add `--no-python-downloads` to uv itself.
Apply these restrictions to the interpreter version probe and the helper invocation, before
the helper can validate its own options. A missing cached interpreter then stays a concrete
failure; do not bootstrap it online or change the caller's policy.

For a standard-library helper requiring Python 3.11 when downloads are allowed, verify and run:

```bash
uv run --no-project --managed-python --python 3.11 python --version
uv run --no-project --managed-python --python 3.11 python <skill-dir>/scripts/<helper>.py <arguments>
```

With offline work or installation denied, use the restricted prefix for both operations:

```bash
uv --offline run --no-project --managed-python --no-python-downloads --python 3.11 python --version
uv --offline run --no-project --managed-python --no-python-downloads --python 3.11 python <skill-dir>/scripts/<helper>.py <arguments>
```

Use the resolved uv executable in place of `uv`. On Windows, for the default install location:

```powershell
$picoScriptUv = Join-Path $env:USERPROFILE '.local\bin\uv.exe'
& $picoScriptUv --version
& $picoScriptUv run --no-project --managed-python --python 3.11 python --version
& $picoScriptUv run --no-project --managed-python --python 3.11 python '<skill-dir>/scripts/<helper>.py' <arguments>
```

Apply the same uv restriction flags in PowerShell when the owning policy requires them.
Use `UV_INSTALL_DIR` instead when it is explicitly configured. `--managed-python` avoids Store
aliases and selects uv-managed Python, downloading it when needed; `--no-project` avoids
discovering or modifying the application's Python project environment. The helper retains its
own arguments, scope, output and exit-code contract. Keep `-I` when the owning command
requires it; do not add it to helpers that rely on ordinary sibling-module imports. A failed download or interpreter probe
is an environment failure, not a successful helper invocation.

Third-party imports still require the owning Skill's dependency preparation and pinned versions.
Do not install packages into the user's system interpreter or substitute an unprepared managed
interpreter for a prepared venv. When preparation needs a bootstrap interpreter, invoke that
preparation helper with the managed prefix above, then use the interpreter from its receipt.
For an owning uv-venv procedure, add `--managed-python --python 3.11` to its uv-venv invocation
when no system Python is available, retaining its destination, restriction flags and dependency
installation steps. Installation denied does not authorize creating a new venv or installing
packages; retain the owning procedure's existing-environment requirement.

When a required helper cannot run, retain the concrete failure and mark its checks unexecuted.
For application delivery review, follow the existing runtime/screenshot owner where required;
source-only candidates do not establish rendering, interaction or performance acceptance.
