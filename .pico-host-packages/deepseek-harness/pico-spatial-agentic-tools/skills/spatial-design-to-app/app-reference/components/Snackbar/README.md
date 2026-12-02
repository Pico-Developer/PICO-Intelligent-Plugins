# Snackbar — App restoration

Read the trigger’s `action` for the business handler and follow its `aria-controls` to the individual `sui-snackbar` declaration. The nearest `sui-snackbar-host` owns the queue. If the trigger declares multiple IDs, read the handler to see which outcome selects each one.

A host supplies the scope for its descendants. Read `LocalSnackbarHostState.current` inside that scope and call `show` from the button’s coroutine. Each HTML notification describes the arguments for one such call.

```kotlin
SnackbarHost {
    val host = LocalSnackbarHostState.current
    val scope = rememberCoroutineScope()
    Button(onClick = { scope.launch { host.show(message = "Done") } }) {
        Text("Show notice")
    }
}
```

The preview places a local host around each trigger and its declarations so each example can be read independently. In a single native window, triggers can share a host and its queue. The Kotlin gallery wraps the three triggers once. A window already wrapped in `PicoTheme` can use its supplied host directly. [Examples.kt](Examples.kt)

| Declaration | Kotlin |
| --- | --- |
| `message`, `description` | Pass the main and optional secondary text to `show`. |
| `slot="leading-icon"` | Use `leadingIcon = { … }` with an Icon or full-color Image. Restore the child’s resource and dimensions. |
| Notification `action="Undo"` | `action = "Undo"` on the string overload creates the default Min button. |
| `slot="trailing-actions"` | Choose the composable overload. Wrap the text in `Text` lambdas and restore the supplied button inside `trailingActions`. Its click calls `performAction()` or `dismiss()` as declared. |
| `duration` in ms | Omit for the 3000ms default, otherwise use `SnackbarDuration.custom(ms)`. |
| `enable-background-material`, `background-color` | `enableBackgroundMaterial` (default true), `backgroundColor` (default null). |

| Trigger ID | Host ID | Notification ID | Result handling |
| --- | --- | --- | --- |
| `copy-link` | `copy-feedback` | `link-copied` or `copy-failed` | Show the clipboard outcome. Both use the default duration. |
| `save-library` | `library-feedback` | `saved-notice` | Replay the saved confirmation after timeout. Undo restores Save to library. |
| `queue-proof` | `proof-feedback` | `proof-queued` | Apply the paper tint and custom Undo. Expiry leaves the proof queued and the notice available to replay. Undo restores Queue proof. |

Use Snackbar in a window. The native Stage implementation returns `SnackbarResult.Failure`. [Resource loading](../../common/resource-loading.md)
