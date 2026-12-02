# UI Audio Feedback

Use this guide to choose an existing system sound for **custom interactions and application results**. Start with the catalog and recommendations below. The [interactive Preview](preview.html) illustrates the choices through custom-content scenarios; it is silent and does not provide acoustic audition.

## Inherit existing feedback

Keep SpatialUI components' built-in sounds by default. Button provides press feedback; Switch provides press and user-caused on/off feedback; Slider paths provide drag feedback, including discrete adjustments where supported. These examples were checked against Button/PicoIndication, Switch, Slider and ScrollIndicator; they are not a complete inventory of every component.

Before adding sound to custom content, check whether its interaction already supplies it. A custom `Box` using `clickable` under the default `PicoTheme` indication can already have press audio. Add only the feedback that is missing. A standard button's press sound and an application's later save-result sound serve different moments.

## Existing sounds and recommended uses

The identifiers below are existing `SpatialSoundEffect` values. Scenarios and trigger timing are recommendations for custom content, not claims that the SDK automatically wires every scenario.

| SDK sound         | Meaning                    | Recommended custom scenario                          | Trigger                                                             |
| ----------------- | -------------------------- | ---------------------------------------------------- | ------------------------------------------------------------------- |
| `OpClick`         | Press acknowledgement      | Custom action region or actionable object            | When an operation press is accepted                                 |
| `OpLongPress`     | Long-press acknowledgement | Custom context menu or secondary action              | When the long-press threshold is recognized                         |
| `OpClose`         | Close operation            | Custom panel or temporary operation UI               | When closing is committed                                           |
| `OpDragBegin`     | Drag started               | Moving a custom object or content                    | Once when actual dragging starts                                    |
| `OpDragEnd`       | Drag ended                 | Completing object movement or placement              | On normal drag completion; do not assume cancellation is completion |
| `OpDragScale`     | Drag adjustment            | Discrete custom adjustment or meaningful scale steps | At meaningful adjustment points, not every pointer update           |
| `StateSelected`   | Selected                   | Adding an object to the current selection            | When the object becomes selected                                    |
| `StateUnselected` | Unselected                 | Removing an object from the current selection        | When the object becomes unselected                                  |
| `StateOn`         | Function on                | Enabling a custom function or mode                   | When the function actually turns on                                 |
| `StateOff`        | Function off               | Disabling a custom function or mode                  | When the function actually turns off                                |
| `StateSuccess`    | Successful result          | Saving, submitting or completing a task              | After a successful result is known                                  |
| `StateFailure`    | Failed result              | Failed operation with a recovery path                | After a failure is known; also show a visible explanation           |

## Choose by meaning

- **Press versus selection:** `OpClick` acknowledges an operation press; `StateSelected` confirms a selection change. Choose what needs communicating. Do not mechanically stack both sounds for every custom object selection.
- **Selection versus enabling:** selecting an object uses Selected/Unselected; enabling a function uses On/Off. Hover alone does not mean selected or enabled.
- **Press versus result:** pressing Submit does not establish success. Wait for the actual result before choosing Success or Failure; avoid replaying the button's press sound in the completion callback.
- **Dragging versus adjustment:** Begin/End describe the operation boundary; DragScale describes meaningful adjustments within it. Repeated updates at the same step need no new sound. Cancellation must not automatically emit normal-completion feedback.

Use sound when it adds useful acknowledgement or result information. Preserve visible state and outcome feedback, especially for errors and recovery. Frequent operations need restrained feedback; do not queue a sound on every frame. Leave ordinary read-only content quiet.

## Custom-content examples

The Preview offers four explicit design examples. Their sound choices illustrate the recommendations; native hit testing, gesture recognition and audio playback are not reproduced.

| Example                                 | Recommended choice                                                                                                             |
| --------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| Select/unselect a scene object          | `StateSelected` / `StateUnselected` when the selection changes; no extra click sound is added by this example                  |
| Enable/disable a custom inspection mode | `StateOn` / `StateOff` when the function changes state                                                                         |
| Move an object                          | `OpDragBegin` on start, `OpDragScale` at a meaningful adjustment, `OpDragEnd` on completion; cancel without a completion sound |
| Save custom content                     | Start the operation, then `StateSuccess` or `StateFailure` after its outcome is known                                          |

Long-press and close recommendations remain available in the catalog. They do not require every application to introduce a menu or an extra panel.

## Minimal SDK integration

In a valid SpatialUI composition, read `LocalAudioEffectPlayer.current`, then call `playSystem` when the chosen event actually happens. PICO system playback supplies the sound; applications do not need to bundle audio files for these system effects.

```kotlin
import com.pico.spatial.ui.platform.LocalAudioEffectPlayer
import com.pico.spatial.ui.platform.SpatialSoundEffect

// Inside a composable. Invoke this callback only after saving really succeeds.
val audioPlayer = LocalAudioEffectPlayer.current
val onSaveSucceeded: () -> Unit = {
    audioPlayer.playSystem(SpatialSoundEffect.StateSuccess)
}
```

The same pattern applies to a custom gesture or selection callback with its chosen sound identifier. Do not trigger playback from recomposition or the native hover DSL. This player exposes system sound selection, not volume, pitch, duration or an audio-file path. Custom audio files and environmental/positional sound require separate audio-resource playback.

The SDK also exposes configuration/player replacement mechanisms for explicit customization needs. Keep standard feedback unchanged in ordinary design work; overriding or muting defaults is not a routine step in this guide.

## Preview limits and design record

No verified distributable system recordings are bundled, so the browser shows the recommended sound name and reason without playing it. It does not synthesize substitute tones. Judge actual system sound character on a PICO device or with verified recordings when available.

When a design needs additional sound, note the target/action, selected identifier and trigger in the existing design record. Include meaningful repetition or cancellation rules when needed. Inherited component defaults require no restatement.
