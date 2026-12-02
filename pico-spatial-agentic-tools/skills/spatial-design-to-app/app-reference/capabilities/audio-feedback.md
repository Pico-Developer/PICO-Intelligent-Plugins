# UI audio feedback — App restoration

Restore additional sound explicitly accepted for custom interactions or application results. The design-side UI Audio Feedback guide owns recommendations; this page owns SDK wiring. A loaded reference never authorizes adding sound to every action. Use [AudioFeedbackExamples.kt](AudioFeedbackExamples.kt) for complete imports and callable event/gesture/result examples.

## Inherit existing feedback

Keep standard component feedback. Button's default indication plays press audio on press, before onClick. Switch additionally plays on/off after a user operation produces its matching checked-state change; an unrelated programmatic checked update does not follow that same path. Slider supports drag and discrete adjustment feedback. These are checked examples, not a promise about every component.

A custom Box with clickable under the default PicoTheme indication may already play press audio. Do not append another OpClick in its onClick. If only one selection sound is accepted for such a custom target, the example uses per-target `indication = null` and manually supplies selection feedback; this also removes that indication's visual treatment. Keep native hover separately and use this only for an explicitly accepted custom target. Do not blanket-replace standard component indications or players.

## Accepted sound and trigger → Native mapping

Obtain `LocalAudioEffectPlayer.current` inside the owning SpatialUI composition and call `playSystem(SpatialSoundEffect.<name>)` from the actual event consumer. The owning SpatialUI container supplies the player; a bare Compose/PicoTheme scope is insufficient. Capture the player for callbacks; keep SDK/UI objects outside the ViewModel. Nested containers can supply their own player, so read it inside the relevant content.

| Accepted identifier             | Event to bind                                                                                                                 |
| ------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| OpClick                         | Accepted operation press, if missing from existing feedback; onClick is normally a completed click, not the press-down moment |
| OpLongPress                     | Recognized long press, once after threshold                                                                                   |
| OpClose                         | Committed custom close                                                                                                        |
| OpDragBegin                     | Actual drag start, once                                                                                                       |
| OpDragScale                     | Meaningful discrete step change during drag, once per changed step                                                            |
| OpDragEnd                       | Normal drag completion; cancellation is separate                                                                              |
| StateSelected / StateUnselected | Accepted user-caused selection change, using resulting selection                                                              |
| StateOn / StateOff              | Accepted user-caused function change, using resulting enabled state                                                           |
| StateSuccess / StateFailure     | Actual operation outcome, after completion                                                                                    |

The identifiers are existing enums. The event mappings are recommended ways to restore accepted behavior, not automatic SDK wiring for arbitrary content. Distinguish click from selection, selection from enabling, and press from result. Do not replay unchanged values or every drag frame. Cancel restores the application's accepted state without synthesizing normal-completion feedback.

This player accepts only the enum. There are no volume, pitch, duration, loop or audio-file parameters to restore. PICO system playback supplies these effects; no app sound files are needed. Background/positional/custom-file audio belongs to separate resource APIs and is not covered here.

## State, results and lifecycle

Invoke feedback at the UI event boundary after the application accepts the corresponding change. The before/after helpers in the examples are for user-operation callbacks, not replaying state snapshots on collection. A rejected change, initialization, recomposition or programmatic restoration does not imply a new sound event.

For asynchronous actions, consume each completion once. The save example calls the actual supplied operation inside a composition-owned coroutine and plays its returned result once; disable repeated submission while pending. Production ViewModel flows should carry consumable outcomes with explicit acknowledgement or another existing single-consumer mechanism. A persistent `success = true` flag collected by LaunchedEffect can replay on screen recreation. Do not add such a flag merely to trigger sound. Coroutine cancellation is not a failed operation and must not generate StateFailure.

Bind DragAudioFeedback.start/step/finish/cancel to the actual gesture recognizer, using the accepted starting step. These helpers do not recognize gestures, move objects or commit placement; keep that app behavior in the existing callbacks and handle rollback on cancel separately. Long-press and close use the same player call at their real recognition/commit boundary. Never put calls in composition bodies or hover DSL evaluation.

## Verification and limits

Review target/action, enum, exact trigger, repetition and cancellation against the accepted functional notes and Preview, including hidden content and delayed results. Inherited defaults need no added configuration. Browser previews are silent event illustrations: they cannot prove acoustic fidelity or Native playback. Verify on a PICO device that additional sounds play once, defaults remain intact and cancel/retry behaves correctly. Preserve visible outcome/error feedback. Report unavailable mappings as material issues instead of inventing API parameters.
