# ScrollIndicator — App restoration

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

[Examples.kt](Examples.kt) includes bounded vertical and horizontal viewports and the film print strip. Keep the indicator and viewport in the same Box and reuse their single scroll state. The Web scroll-request event does not require an app callback. The film strip uses its preview images in order as crop-to-fill painters.
