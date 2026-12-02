# Snackbar

The preview shows one notification at a time, centered 80dp above its bottom edge. [Open the preview](preview.html).

## Declare and show a notification

Place the trigger and its notification inside one `sui-snackbar-host`. The trigger’s `action` names the business operation. Its `aria-controls` identifies the notification to read by ID.

```html
<sui-snackbar-host id="feedback">
  <sui-button id="save" action="saveToLibrary" aria-controls="saved-notice">
    <sui-text text="Save to library"></sui-text>
  </sui-button>
  <sui-snackbar id="saved-notice" message="Saved to library" action="Undo">
    <sui-icon slot="leading-icon" name="ic_check_circle" size="24"></sui-icon>
  </sui-snackbar>
</sui-snackbar-host>
```

The host supplies the trigger’s display scope. The notification element supplies the arguments for one call to `show`. In this example the handler obtains both from the button:

```js
const save = document.getElementById('save');
const host = save.closest('sui-snackbar-host');
const notice = host.querySelector('#' + save.getAttribute('aria-controls'));
save.addEventListener('click-action', async () => {
  await saveToLibrary();
  if (await host.show(notice) === 'action-performed') await undoSave();
});
```

`saveToLibrary` and `undoSave` are the caller’s operations. On expiry, `show` returns `dismissed` and the item stays saved. Requests to the same host appear in order.

| Declaration | Default | Use |
| --- | --- | --- |
| `message`, `description` | Main text required, secondary text empty | Display the operation result and optional detail. |
| `slot="leading-icon"` | Empty | Supply an Icon or a sized image, including a full-color SVG. |
| `action="Undo"` on the notification | Empty | Label for the built-in Min button. |
| `slot="trailing-actions"` | Empty | Supply a custom button. Its `action="performAction"` reports the action result; `action="dismiss"` closes the message. |
| `duration` | 3000ms | Time on screen. |
| `enable-background-material`, `background-color` | True, no tint | Control the Thickest material and the whole notification’s tint. |

## Preview examples

Copy link declares both clipboard outcomes in `aria-controls`, success first. Save to library uses a check icon and the default Undo. Print queue declares its paper-stock image, secondary text, warm tint, five-second duration and custom Undo under `proof-queued`. Each example keeps its trigger and declarations in a local host. After saving or queuing, the trigger can show the same notice again. Undo restores the original trigger, including after a replay. The SDK supplies the surrounding padding and the 16dp gap after leading content.
