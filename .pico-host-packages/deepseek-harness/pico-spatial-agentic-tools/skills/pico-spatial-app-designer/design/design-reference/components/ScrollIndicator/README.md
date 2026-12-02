# ScrollIndicator

A floating scroll bar for a scrolling view. Vertical 18x120, horizontal 120x18.

| Web | SDK |
| --- | --- |
| `for="viewport-id"` | Share the viewport's ScrollState, LazyListState, LazyGridState or LazyStaggeredGridState. Scroll position and thumb fraction come from that state. |
| `orientation="Vertical/Horizontal"` | Pass orientation alongside ScrollState. Lazy layouts supply their own orientation. |
| Same-cell grid overlay and `alignment` | A Box wraps the content and indicator. Default alignment is CenterEnd vertically, BottomCenter horizontally. |
| `interaction-padding` or `interaction-padding-start/end/top/bottom` | paddingForInteraction. At CenterEnd the default is start 12dp/end 2dp. At BottomCenter it is top 12dp/bottom 2dp. The extra area accepts drags. |
| `min-visible-size` | Default 120dp. The scrollable viewport must exceed this length along its axis. |
| `dismiss-after` | Default 3000ms. Starts hidden, appears on scrolling and hides after activity stops. |
| `track-color / indicator-color / scroll-marks-color / background-color` | trackColor / indicatorColor / scrollMarksColor / backgroundColor. Marks appear while held and the background appears on interaction. |
| `scrolling-mark-size` | Size of pressed scroll marks, default 2dp. |

[Preview](preview.html) compares a vertical list and a horizontal strip at default colors. Constrain the viewport and put it and the indicator in the same grid cell. The film strip owns its photos and dark background; the indicator overrides only the four colors. Scroll the viewport to reveal the control, then drag it to scroll the viewport.

The desktop preview also accepts a vertical mouse wheel over a horizontal strip and mouse dragging on the list or photos. These controls operate the viewport; restore native scrolling with the shared state.
