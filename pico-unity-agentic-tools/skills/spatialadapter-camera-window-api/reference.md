# Camera And Window API

This file covers the public camera-facing APIs used to create and control spatial windows.

## `SpatialCamera`

### Role

- Unity component that represents a spatial window definition.
- The runtime opens at most one active spatial camera window at a time via `SpatialCamera.Current`.

### Nested Enum: `SpatialCamera.CameraMode`

- `Constrained` (also called Shared Space)
  - Creates a bounded spatial window/container.
  - Uses size metadata from `SpatialCameraConfiguration`.
  - Packaged asset: `Default Spatial Camera Configuration`.
- `Unconstrained` (also called Fullspace or Full Space)
  - Creates a stage-style window/world presentation.
  - Packaged asset: `Default Unconstrained Spatial Camera Configuration`.
  - Used by the runtime when syncing `XROrigin` offsets.

### Static Property: `Current`

- Type: `SpatialCamera`
- Purpose: returns the camera whose spatial window is currently open.
- Output states:
  - A `SpatialCamera` instance when a window is open.
  - `null` when no spatial window is currently open.

### Static Property: `DefaultConfiguration`

- Type: `SpatialCameraConfiguration`
- Purpose: fallback configuration used when a camera has no explicit `OutputConfiguration`.
- Output states:
  - A configuration assigned from `SpatialAdapterResourceData.DefaultSpatialCameraConfiguration`.
  - `null` if no default has been configured yet.

### Property: `CurrentConfiguration`

- Type: `SpatialCameraConfiguration`
- Purpose: returns the active configuration for this camera.
- Output states:
  - `OutputConfiguration` when it is assigned.
  - `DefaultConfiguration` otherwise.

### Property: `Mode`

- Type: `SpatialCamera.CameraMode`
- Purpose: convenience accessor for `CurrentConfiguration.mode`.
- Output states:
  - `Constrained`
  - `Unconstrained`

### Property: `OutputDimensions`

- Type: `Vector3`
- Purpose: convenience accessor for `CurrentConfiguration.outputDimensions`.
- Output states:
  - Window dimensions in meters.

### Property: `WindowOpen`

- Type: `bool`
- Purpose: reports whether this camera is the active open spatial window.
- Output states:
  - `true`: this instance is `SpatialCamera.Current`.
  - `false`: another camera is active or no window is open.

### Serialized Fields

- `Dimensions`
  - Type: `Vector3`
  - Meaning: gizmo/reference size of the local camera volume.
- `OutputConfiguration`
  - Type: `SpatialCameraConfiguration`
  - Meaning: explicit configuration asset for this window.
- `OpenWindowOnLoad`
  - Type: `bool`
  - Meaning: if `true`, the camera opens its window in `Awake()`.

### `void OpenWindow()`

- Purpose: closes any currently active spatial window and opens this one.
- Arguments: none.
- Output states:
  - Returns `void`.
  - Sets `SpatialCamera.Current = this`.
  - Queues a backend open-window request through `SpatialAdapterRuntime.Instance`.

### `void CloseWindow()`

- Purpose: closes this spatial window if it is active.
- Arguments: none.
- Output states:
  - Returns `void`.
  - Sets `SpatialCamera.Current = null`.
  - Queues a backend close-window request.

### `Matrix4x4 GetRootTransform()`

- Purpose: calculates the matrix used to position the backend's root/window container relative to the Unity transform.
- Arguments: none.
- Output states:
  - Returns a `Matrix4x4` that combines:
    - inverse local/world transform
    - inverse `Dimensions` scale
    - backend window depth offset correction
    - `OutputDimensions` scale
- Use this when mirroring the camera into the backend.

## `SpatialCameraConfigurationData`

### Role

- Compact value type sent to native code for default window configuration and open-window calls.

### Constructor: `SpatialCameraConfigurationData(SpatialCamera.CameraMode mode, Vector3 outputDimensions)`

- Purpose: creates the struct sent to native code.
- Arguments:
  - `mode`: backend camera/window mode.
  - `outputDimensions`: output size in meters.
- Output states:
  - Returns a populated `SpatialCameraConfigurationData` value.

## `SpatialCameraConfiguration`

### Role

- `ScriptableObject` that stores reusable spatial window settings.

### Serialized Fields

- `outputDimensions`
  - Type: `Vector3`
  - Meaning: width, height, and depth of the spatial output volume in meters.
- `mode`
  - Type: `SpatialCamera.CameraMode`
  - Meaning: constrained window vs unconstrained stage behavior.

### `SpatialCameraConfigurationData GetData()`

- Purpose: converts the scriptable object into the compact native payload.
- Arguments: none.
- Output states:
  - Returns a new `SpatialCameraConfigurationData` containing the current `mode` and `outputDimensions`.

### `Dictionary<string, string> GetCustomMetaData()`

- Purpose: builds platform metadata used to describe the spatial window/container to the host system.
- Arguments: none.
- Output states:
  - Returns a metadata dictionary whose keys depend on `mode`.
  - For `Constrained`, keys include:
    - `pico.spatial.windowcontainer.id`
    - `pico.spatial.windowcontainer.style`
    - `pico.spatial.windowcontainer.defaultsize`
    - `pico.spatial.windowcontainer.minsize`
    - `pico.spatial.windowcontainer.maxsize`
    - `pico.spatial.windowcontainer.resizerestriction`
  - For `Unconstrained`, keys include:
    - `pico.spatial.stage.id`
    - `pico.spatial.stage.style`

## Agent Guidance

- If you need a normal bounded app window, prefer `CameraMode.Constrained` (Shared Space).
- If you need a stage/world-style presentation that follows XR origin behavior, prefer `CameraMode.Unconstrained` (Fullspace).
- If `OutputConfiguration` is omitted on a `SpatialCamera`, ensure `SpatialAdapterResourceData.DefaultSpatialCameraConfiguration` is set or the runtime may not have a usable fallback.
- If the scene has an XR Origin, or the project uses XR Hands or AR Foundation, and the user didn't name a mode, ask whether to use Fullspace and name the detected signals. AR Anchors are covered by the AR Foundation package signal; do not scan for them separately. Follow Output Mode Selection in `SKILL.md`.

## Unity MCP Pattern

Both scripts follow the `Unity_RunCommand` rules used by the scene setup skill. The class is `internal class CommandScript : IRunCommand`. Spatial Adapter and XR Origin types are resolved with `Type.GetType` because the tool compiler doesn't reference those assemblies and `System.Reflection` is blocked. Expected outcomes are reported with `result.Log` / `result.LogError`, not `LogWarning`.

### Fullspace signal detection (read-only)

```csharp
using System;
using UnityEngine;
using UnityEngine.SceneManagement;
using PackageInfo = UnityEditor.PackageManager.PackageInfo;

internal class CommandScript : IRunCommand
{
    public void Execute(ExecutionResult result)
    {
        Scene scene = SceneManager.GetActiveScene();
        result.Log("XR Origin in scene: {0}", HasComponent(scene, "Unity.XR.CoreUtils.XROrigin, Unity.XR.CoreUtils"));
        result.Log("XR Hands package: {0}", PackageInfo.FindForPackageName("com.unity.xr.hands") != null);
        result.Log("AR Foundation package: {0}", PackageInfo.FindForPackageName("com.unity.xr.arfoundation") != null);
    }

    // Unresolved types mean the package is absent, which is "not present", not an error.
    static bool HasComponent(Scene scene, string assemblyQualifiedName)
    {
        Type type = Type.GetType(assemblyQualifiedName);
        if (type == null)
            return false;

        foreach (GameObject root in scene.GetRootGameObjects())
        {
            if (root.GetComponentsInChildren(type, true).Length > 0)
                return true;
        }

        return false;
    }
}
```

### Output configuration assignment

Run this only after the mode is decided. Set `UseUnconstrained = true` only when the user asked for Fullspace or answered yes to the signal question. Save the scene in a separate command afterwards.

```csharp
using System;
using UnityEngine;
using UnityEditor;
using UnityEngine.SceneManagement;
using UnityEditor.SceneManagement;

internal class CommandScript : IRunCommand
{
    private const string SpatialCameraTypeName = "ByteDance.PICO.SpatialAdapter.SpatialCamera, ByteDance.PICO.SpatialAdapter.Runtime";
    // True only when the user chose Fullspace (asked explicitly, or answered yes to the signal question).
    private const bool UseUnconstrained = false;
    private const string ConstrainedConfigPath = "Packages/com.bytedance.pico.spatialadapter/Resources/Default Spatial Camera Configuration.asset";
    private const string UnconstrainedConfigPath = "Packages/com.bytedance.pico.spatialadapter/Resources/Default Unconstrained Spatial Camera Configuration.asset";

    public void Execute(ExecutionResult result)
    {
        Scene scene = SceneManager.GetActiveScene();
        Type cameraType = Type.GetType(SpatialCameraTypeName);
        if (cameraType == null)
        {
            result.LogError("SpatialCamera type not found; check that the Spatial Adapter runtime package is installed.");
            return;
        }

        Component camera = null;
        int count = 0;
        foreach (GameObject root in scene.GetRootGameObjects())
        {
            foreach (Component found in root.GetComponentsInChildren(cameraType, true))
            {
                camera = found;
                ++count;
            }
        }

        if (count != 1)
        {
            result.LogError("Expected exactly one SpatialCamera in {0}, found {1}; use spatialadapter-scene-setup first.", scene.name, count);
            return;
        }

        string path = UseUnconstrained ? UnconstrainedConfigPath : ConstrainedConfigPath;
        string expectedMode = UseUnconstrained ? "Unconstrained" : "Constrained";
        UnityEngine.Object config = AssetDatabase.LoadMainAssetAtPath(path);
        SerializedProperty mode = config != null ? new SerializedObject(config).FindProperty("mode") : null;
        if (mode == null || mode.enumNames[mode.enumValueIndex] != expectedMode)
        {
            result.LogError("{0} is missing or does not use {1} mode; configuration not assigned.", path, expectedMode);
            return;
        }

        SerializedObject serializedCamera = new SerializedObject(camera);
        SerializedProperty output = serializedCamera.FindProperty("OutputConfiguration");
        UnityEngine.Object previous = output.objectReferenceValue;
        result.RegisterObjectModification(camera);
        output.objectReferenceValue = config;
        serializedCamera.ApplyModifiedProperties();
        EditorSceneManager.MarkSceneDirty(scene);
        result.Log("{0}: OutputConfiguration {1} -> {2} ({3})", camera.gameObject,
            previous != null ? previous.name : "none (default)", config.name, expectedMode);
    }
}
```
