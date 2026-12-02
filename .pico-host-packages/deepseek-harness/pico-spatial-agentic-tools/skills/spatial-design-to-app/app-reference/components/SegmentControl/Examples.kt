package com.example.appreference.segmentcontrol

import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.layout.ContentScale
import com.pico.spatial.ui.design.Icon
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.ui.Alignment
import androidx.compose.ui.unit.dp
import androidx.compose.ui.text.style.TextOverflow
import com.pico.spatial.ui.design.SearchField
import com.pico.spatial.ui.design.Button
import com.pico.spatial.ui.design.ButtonDefaults
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import com.pico.spatial.ui.design.SegmentControl
import com.pico.spatial.ui.design.SegmentControlDefaults
import com.pico.spatial.ui.design.SegmentItem
import com.pico.spatial.ui.design.Text
import com.pico.spatial.ui.design.containerCornerRadius
import com.pico.spatial.ui.design.itemContentPadding
import com.pico.spatial.ui.design.textStyle

@Composable
fun Segments(labels: List<String>, selected: Int, modifier: Modifier = Modifier, onSelect: (Int) -> Unit) {
    val size = SegmentControlDefaults.Regular
    SegmentControl(modifier = modifier.height(size.height), cornerRadius = size.containerCornerRadius()) {
        labels.forEachIndexed { index, label ->
            SegmentItem(selected = selected == index, onClick = { onSelect(index) },
                title = { Text(label) }, contentPadding = size.itemContentPadding(), textStyle = size.textStyle())
        }
    }
}

// Design input: search width 320dp, filter width 360dp, gap 12dp.
@Composable
fun FixedSearchAndFilterRow(
    query: String,
    selected: Int,
    onQuery: (String) -> Unit,
    onSelect: (Int) -> Unit,
) {
    Row(
        horizontalArrangement = Arrangement.spacedBy(12.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        SearchField(
            value = query,
            onValueChange = onQuery,
            onSearch = {},
            modifier = Modifier.width(320.dp),
            placeholder = {
                Text("Search nodes", maxLines = 1, softWrap = false, overflow = TextOverflow.Ellipsis)
            },
        )
        Segments(
            labels = listOf("All", "Available", "Degraded", "Failed"),
            selected = selected,
            modifier = Modifier.width(360.dp),
            onSelect = onSelect,
        )
    }
}

// Design input: search fills the remaining space after bounded filters and action.
// Paired 900dp example in README.md; 240dp is a design value for this example only.
// The parent constrains the group; SegmentItem weights divide only that group.
@Composable
fun SearchAndFilterRow(query: String, selected: Int, onQuery: (String) -> Unit,
                       onSelect: (Int) -> Unit, onTrace: () -> Unit) {
    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp),
        verticalAlignment = Alignment.CenterVertically) {
        SearchField(value = query, onValueChange = onQuery, onSearch = {},
            modifier = Modifier.weight(1f), placeholder = {
                Text("Search nodes", maxLines = 1, softWrap = false, overflow = TextOverflow.Ellipsis)
            })
        Segments(listOf("All", "Ready", "Error"), selected, Modifier.width(240.dp), onSelect)
        Button(onClick = onTrace, size = ButtonDefaults.Small) { Text("Trace") }
    }
}

// Resolve the named assets with the app's resource loader.
@Composable
fun BasicSegments(asset: @Composable (String) -> Painter) {
    Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
        for (size in listOf(SegmentControlDefaults.Small, SegmentControlDefaults.Regular, SegmentControlDefaults.Rich)) {
            val rich = size == SegmentControlDefaults.Rich
            var selected by remember { mutableIntStateOf(if (rich) 0 else 1) }
            val labels = if (rich) listOf("List", "Grid", "Gallery") else listOf("Day", "Week", "Month")
            val icons = listOf("ic_list", "ic_grid", "ic_image_fill")
            SegmentControl(modifier = Modifier.height(size.height), cornerRadius = size.containerCornerRadius()) {
                labels.forEachIndexed { index, label ->
                    SegmentItem(
                        selected = index == selected,
                        onClick = { selected = index },
                        title = { Text(label) },
                        icon = if (rich) ({ Icon(asset(icons[index]), null, Modifier.size(24.dp)) }) else null,
                        textStyle = size.textStyle(),
                        contentPadding = size.itemContentPadding(),
                    )
                }
            }
        }
    }
}

@Composable
fun ReadingEdition() {
    val size = SegmentControlDefaults.Regular
    var edition by remember { mutableIntStateOf(0) }
    Column(
        Modifier.clip(RoundedCornerShape(14.dp)).background(Color(0xFFF0F4EF)).padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(18.dp),
    ) {
        SegmentControl(
            modifier = Modifier.height(size.height),
            cornerRadius = size.containerCornerRadius(),
            backgroundColor = Color(0xFFDCE6DF),
        ) {
            listOf("Original (pinyin)", "Translation").forEachIndexed { index, label ->
                SegmentItem(
                    selected = edition == index,
                    onClick = { edition = index },
                    title = { Text(label) },
                    textStyle = size.textStyle(),
                    contentPadding = size.itemContentPadding(),
                    colors = SegmentControlDefaults.colors(
                        itemContentColor = Color(0xFF345447),
                        selectedItemBackgroundColor = Color(0xFF315C4B),
                        selectedItemContentColor = Color.White,
                    ),
                )
            }
        }
        Text(if (edition == 0) "Shān sè rù hú." else "The mountains are reflected in the lake.", color = Color(0xFF213E32))
    }
}

@Composable
private fun PostcardOptions(
    options: List<Pair<String, String>>,
    selected: Int,
    onSelect: (Int) -> Unit,
    asset: @Composable (String) -> Painter,
) {
    val size = SegmentControlDefaults.Regular
    SegmentControl(
        modifier = Modifier.fillMaxWidth().height(size.height),
        cornerRadius = 10.dp,
        backgroundColor = Color(0xFFE8DACA),
    ) {
        options.forEachIndexed { index, (label, icon) ->
            SegmentItem(
                selected = selected == index,
                onClick = { onSelect(index) },
                contentPadding = size.itemContentPadding(),
                textStyle = size.textStyle(),
                colors = SegmentControlDefaults.colors(
                    itemContentColor = Color(0xFF503D32),
                    selectedItemBackgroundColor = Color(0xFFA04029),
                    selectedItemContentColor = Color.White,
                ),
                title = {
                    Row(horizontalArrangement = Arrangement.spacedBy(4.dp), verticalAlignment = Alignment.CenterVertically) {
                        Icon(asset(icon), null, Modifier.size(16.dp))
                        Text(label)
                    }
                },
            )
        }
    }
}

@Composable
fun LandscapePostcard(asset: @Composable (String) -> Painter) {
    val times = listOf("Dawn" to "ic_sunrise", "Noon" to "ic_sun_outline", "Dusk" to "ic_sunset", "Night" to "ic_moon_stars")
    val conditions = listOf("Clear" to "ic_sun_outline", "Rain" to "ic_cloud_rain", "Snow" to "ic_snowflake")
    val tints = listOf(Color(0x52FABB80), Color.Transparent, Color(0x68DC694C), Color(0xB815224C))
    var time by remember { mutableIntStateOf(0) }
    var weather by remember { mutableIntStateOf(0) }

    Column(Modifier.clip(RoundedCornerShape(14.dp)).background(Color(0xFFFFF2DF))) {
        Box(Modifier.fillMaxWidth().aspectRatio(8f / 3f)) {
            Image(asset("lake-scene.svg"), "Mountain lake · ${times[time].first} · ${conditions[weather].first}",
                Modifier.matchParentSize(), contentScale = ContentScale.Crop)
            Box(Modifier.matchParentSize().background(tints[time]))
            if (weather != 0) {
                Image(asset(if (weather == 1) "rain.svg" else "snow.svg"), null,
                    Modifier.matchParentSize(), contentScale = ContentScale.Crop)
            }
        }
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text("Time of day", color = Color(0xFF483324))
            PostcardOptions(times, time, { time = it }, asset)
            Text("Weather", color = Color(0xFF483324))
            PostcardOptions(conditions, weather, { weather = it }, asset)
        }
    }
}
