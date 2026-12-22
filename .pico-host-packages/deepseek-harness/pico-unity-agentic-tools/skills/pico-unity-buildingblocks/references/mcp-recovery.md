# Unity MCP relay recovery

Use this workflow when required native tools are missing or only
`get_unity_relay_status` is advertised. That tool reports recovery status, not
Editor readiness; discover and call its exact Host-advertised name.

1. Inspect the intended project without launching the relay:

   ```bash
   pico-cli unity doctor --project-path "$PROJECT_ROOT" --format json
   ```

   `pico-cli unity status` is an alias for the same diagnostic. If the installed
   CLI lacks these commands, report that version/capability gap; do not invent a
   command or treat missing diagnostics as readiness.

2. Unity MCP through `com.unity.ai.assistant` requires **Unity 6 or later
   (6000.0+)**. Check `ProjectSettings/ProjectVersion.txt`. Unity 2022.3 LTS and
   earlier cannot use this package. Report the requirement and obtain approval
   before changing the project's Editor version. Do not repeatedly search for
   the package in an unsupported Editor.

3. For a missing AI Assistant package, give the developer the UPM steps: open
   **Window > Package Manager**, click **+ > Add package by name**, enter
   **`com.unity.ai.assistant`**, and install a supported version. Preserve an
   existing supported package version. Do not hand-edit `Packages/manifest.json`
   or attempt `pico_xr_package` when native package tools are unavailable.

4. Open the intended project in Unity, let import/compilation finish, and open
   **Edit > Project Settings > AI > Unity MCP**. Confirm the bridge is
   **Running** and enable the exact tools missing from this operation's call
   chain. Package installation alone does not prove Editor or native tool readiness.

5. Use the Host's supported reconnect / restart-MCP action for **only this
   Unity MCP server**, then rediscover the required native tools. Do not require
   a full session restart by default. If the Host has no supported reconnect
   action, report that limitation and its supported activation steps. Do not
   promise hot recovery on the existing transport.

6. Recompute `required_tools` and `missing_tools`, including transitive
   dependencies and post-write verification before any mutation. Resume the
   original authorized request only when every required native tool is visible.
   Report a remaining blocker without starting a partial call chain. A completed
   project's relay repair must not reset `pico_unity_init_completed` or rerun
   initialization.
