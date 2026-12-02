package com.example.appreference.tabbar

import androidx.compose.foundation.Image
import androidx.compose.ui.Alignment
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import com.pico.spatial.ui.design.NumberBadge
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.runtime.State
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.Icon
import com.pico.spatial.ui.design.SegmentControl
import com.pico.spatial.ui.design.SegmentItem
import com.pico.spatial.ui.design.PicoTheme
import com.pico.spatial.ui.design.Text
import com.pico.spatial.ui.design.windows.TabBar
import com.pico.spatial.ui.foundation.dsl.DefaultWindowContainer
import com.pico.spatial.ui.foundation.dsl.SpatialAppScope

// Adapt this pattern inside the project's existing SpatialAppScope entry. TabBar resolves the
// enclosing DefaultWindowContainer as its parent; it is not part of the page layout and needs no
// offset, padding, hover timer, or Z transform from application code.
fun attachedDestinationWindow(
    scope: SpatialAppScope,
    selected: State<Int>,
    onSelect: (Int) -> Unit,
    homeIcon: Painter,
    libraryIcon: Painter,
    destinationContent: @Composable (Int) -> Unit,
) = with(scope) {
    DefaultWindowContainer {
        PicoTheme {
            // Read the app's selection here so both consumers recompose when onSelect updates it.
            val selectedIndex = selected.value
            IconDestinations(selectedIndex, onSelect, homeIcon, libraryIcon)
            destinationContent(selectedIndex)
        }
    }
}

// Guide defaults for icon-and-label items; use explicit design values when provided.
@Composable
fun IconDestinations(
    selected: Int,
    onSelect: (Int) -> Unit,
    homeIcon: Painter,
    libraryIcon: Painter,
) {
    TabBar {
        item(
            selected = selected == 0,
            onClick = { onSelect(0) },
            modifier = Modifier.widthIn(min = 84.dp),
            mainContent = {
                Icon(homeIcon, contentDescription = "Discover", modifier = Modifier.size(24.dp))
            },
            supportContent = { Text("Discover") },
        )
        item(
            selected = selected == 1,
            onClick = { onSelect(1) },
            modifier = Modifier.widthIn(min = 84.dp),
            mainContent = {
                Icon(libraryIcon, contentDescription = "Library", modifier = Modifier.size(24.dp))
            },
            badge = { NumberBadge(number = 3) },
            supportContent = { Text("Library") },
        )
    }
}

// Text-only destinations use mainContent directly and have no expanding label.
@Composable
fun Destinations(selected: Int, onSelect: (Int) -> Unit) {
    TabBar {
        item(selected = selected == 0, onClick = { onSelect(0) }, mainContent = { Text("Discover") })
        item(selected = selected == 1, onClick = { onSelect(1) }, mainContent = { Text("Library") })
    }
}

// Inside the same WindowContainer, one selection drives both the bar and its visible page.
@Composable
fun TextDestinationPages() {
    var selected by remember { mutableIntStateOf(0) }
    Destinations(selected, onSelect = { selected = it })
    Column {
        Text(if (selected == 0) "Discover" else "Library")
        Text(if (selected == 0) "New releases this week" else "Your saved albums")
    }
}

@Composable
fun FieldJournalTabs(selected: Int, onSelect: (Int) -> Unit) {
    var habitat by remember { mutableIntStateOf(0) }
    TabBar(extraContentHeight = 40.dp) {
        listOf("Journal", "Specimens").forEachIndexed { index, title ->
            val active = selected == index
            item(
                selected = active, onClick = { onSelect(index) },
                mainContent = { Text(title) },
                extraContent = if (index == 1) {
                    {
                        SegmentControl(modifier = Modifier.fillMaxSize()) {
                            listOf("All", "Riverbank").forEachIndexed { option, label ->
                                SegmentItem(
                                    selected = habitat == option,
                                    onClick = { habitat = option },
                                    title = { Text(label) },
                                )
                            }
                        }
                    }
                } else null,
            )
        }
    }
    Column(
        Modifier.fillMaxWidth().background(Color(0xFFE5E9EF), RoundedCornerShape(20.dp))
            .padding(start = 28.dp, top = 32.dp, end = 28.dp, bottom = 22.dp),
    ) {
        if (selected == 0) {
            Text("Morning survey")
            Text("Willow bend · 08:40")
        } else {
            Text("Specimens")
            val specimens = listOf("Water mint" to "Riverbank", "Wood sorrel" to "Woodland", "Marsh marigold" to "Riverbank")
            specimens.filter { habitat == 0 || it.second == "Riverbank" }.forEach { (name, place) ->
                Row(Modifier.fillMaxWidth().padding(vertical = 6.dp), horizontalArrangement = Arrangement.SpaceBetween) {
                    Text(name)
                    Text(place, color = Color(0xFF485760), style = PicoTheme.typography.bodySmall)
                }
            }
        }
    }
}

@Composable
fun CyanotypeExhibition(print: Painter, pictureIcon: Painter, catalogueIcon: Painter) {
    var selected by remember { mutableIntStateOf(0) }
    val forest = Color(0xFF21483C)
    val ivory = Color(0xFFF6F3E6)
    TabBar {
        listOf("Exhibition" to pictureIcon, "Catalogue" to catalogueIcon).forEachIndexed { index, (label, icon) ->
            val active = selected == index
            item(
                selected = active,
                onClick = { selected = index },
                modifier = if (active) Modifier.background(forest) else Modifier,
                mainContent = {
                    val foreground = if (active) ivory else forest
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Icon(icon, contentDescription = null, modifier = Modifier.size(20.dp), tint = foreground)
                        Text(label, color = foreground)
                    }
                },
            )
        }
    }
    Column(Modifier.fillMaxWidth().background(forest, RoundedCornerShape(16.dp)).padding(20.dp)) {
        if (selected == 0) {
            Image(print, "A wooden boardwalk across the wetland", Modifier.fillMaxWidth().height(200.dp), contentScale = ContentScale.Crop)
            Spacer(Modifier.height(12.dp))
        }
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
            Text("Boardwalk", color = ivory, style = PicoTheme.typography.titleLarge.copy(fontFamily = FontFamily.Serif))
            Text(if (selected == 0) "Cyanotype on paper" else "Catalogue record", color = Color(0xFFC4D3C9), style = PicoTheme.typography.bodySmall)
        }
        if (selected == 1) {
            Spacer(Modifier.height(18.dp))
            for ((label, value) in listOf("Process" to "Cyanotype", "Paper" to "Cotton rag", "Print size" to "24 × 30 cm")) {
                Spacer(Modifier.fillMaxWidth().height(1.dp).background(Color(0xFF617B6D)))
                Row(Modifier.fillMaxWidth().padding(vertical = 10.dp), horizontalArrangement = Arrangement.SpaceBetween) {
                    Text(label, color = ivory)
                    Text(value, color = ivory)
                }
            }
        }
    }
}
