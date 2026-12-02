package com.example.appreference.titlebar

import androidx.compose.foundation.gestures.Orientation
import androidx.compose.foundation.selection.selectable
import androidx.compose.runtime.*
import androidx.compose.foundation.background
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.layout.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*

@Composable
fun CenteredSettingsTitle() {
    TitleBar(
        modifier = Modifier.fillMaxWidth(),
        title = { Text("Settings", fontWeight = FontWeight.Bold) },
        titleAlignment = TitleAlignment.CenterInBar,
    )
}

@Composable
fun Heading(title: String, query: String, onQuery: (String) -> Unit, onSearch: (String) -> Unit,
    titleWeight: FontWeight = FontWeight.Bold) {
    TitleBar(titleAlignment = TitleAlignment.Center, title = {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            // Chain recommendation: change only primary-title weight; preserve other inherited styling.
            Text(title, fontWeight = titleWeight)
            // Consume the remaining title-slot width and keep search at its trailing edge.
            Spacer(modifier = Modifier.weight(1f))
            SearchField(value = query, onValueChange = onQuery, onSearch = onSearch,
                modifier = Modifier.width(280.dp))
        }
    })
}

@Composable
fun HeadingWithLeadingAction(
    title: String,
    actionIcon: Painter,
    actionLabel: String,
    onAction: () -> Unit,
    titleWeight: FontWeight = FontWeight.Bold,
    titleAlignment: TitleAlignment = TitleAlignment.Center,
) {
    // Supply the accepted close/back icon and a localized accessible action label.
    // Keep TitleBar's own height/insets; body padding belongs below this component.
    TitleBar(
        modifier = Modifier.fillMaxWidth(),
        titleAlignment = titleAlignment,
        title = { Text(title, fontWeight = titleWeight) },
        leadingActions = {
            IconButton(onClick = onAction, size = IconButtonDefaults.Small) {
                Icon(
                    painter = actionIcon,
                    contentDescription = actionLabel,
                    modifier = Modifier.size(18.dp),
                )
            }
        },
    )
}

@Composable
fun LibrarySearchBar(query: String, onQuery: (String) -> Unit, onSearch: (String) -> Unit,
    plus: Painter, createLibraryItem: () -> Unit) {
    TitleBar(
        modifier = Modifier.fillMaxWidth().background(Color(0xFF192E33), RoundedCornerShape(16.dp)),
        colors = TitleBarDefaults.titleBarColors(titleColor = Color(0xFFFFFFFF)),
        trailingGap = 12.dp,
        title = {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(16.dp),
                verticalAlignment = Alignment.CenterVertically) {
                Column(Modifier.weight(1f)) {
                    Text("Library", fontWeight = FontWeight.Bold)
                    Text("Personal collection", style = PicoTheme.typography.bodyMedium, color = Color(0xFFBDCFD0))
                }
                SearchField(value = query, onValueChange = onQuery, onSearch = onSearch,
                    modifier = Modifier.width(280.dp), placeholder = { Text("Search library") },
                    colors = SearchFieldDefaults.searchFieldColors(
                        backgroundColor = Color(0xFFDEE9E8), focusedColor = Color.White,
                        textColor = Color(0xFF192E33), placeholderColor = Color(0xFF485F63),
                    ))
            }
        },
        trailingActions = {
            Button(onClick = createLibraryItem, size = ButtonDefaults.Regular,
                colors = ButtonDefaults.buttonColors(containerColor = Color.Transparent, contentColor = Color(0xFFFFFFFF)),
                leadingIcon = { Icon(plus, null, Modifier.size(16.dp)) }) { Text("Create") }
        },
    )
}

@Composable
fun BasicTitleBarLayouts(icon: (String) -> Painter, onAction: (String) -> Unit, onSearch: (String) -> Unit) {
    Column {
        CenteredSettingsTitle()
        TitleBar(
            titleAlignment = TitleAlignment.CenterInBar,
            title = { Text("Gallery", fontWeight = FontWeight.Bold) },
            leadingActions = {
                BarAction(icon("ic_arrow_left"), "Back") { onAction("arrow_left") }
            },
            trailingActions = {
                BarAction(icon("ic_star"), "Favorite") { onAction("star") }
                BarAction(icon("ic_share"), "Share") { onAction("share") }
            },
        )
        TitleBar(
            titleAlignment = TitleAlignment.CenterInBar,
            title = { Destinations(listOf("All", "Photos", "Albums", "People", "Places", "Saved"), 0) },
            leadingActions = {
                BarAction(icon("ic_arrow_left"), "Back") { onAction("arrow_left") }
            },
            trailingActions = {
                BarAction(icon("ic_plus"), "Add") { onAction("plus") }
            },
        )
        TitleBar(
            titleAlignment = TitleAlignment.Center,
            title = { Text("Document", fontWeight = FontWeight.Bold) },
            leadingActions = {
                BarAction(icon("ic_arrow_left"), "Back") { onAction("arrow_left") }
            },
            trailingActions = {
                BarAction(icon("ic_search_minus"), "Zoom out") { onAction("search_minus") }
                BarAction(icon("ic_search_plus"), "Zoom in") { onAction("search_plus") }
                Divider(modifier = Modifier.height(20.dp), orientation = Orientation.Vertical)
                BarAction(icon("ic_share"), "Share") { onAction("share") }
            },
        )
        TitleBar(
            titleAlignment = TitleAlignment.Center,
            title = { Destinations(listOf("Recommended", "Games", "Free", "Apps"), 1) },
            trailingActions = {
                var query by remember { mutableStateOf("") }
                SearchField(value = query, onValueChange = { query = it }, onSearch = onSearch,
                    modifier = Modifier.width(240.dp), placeholder = { Text("Search") },
                    leadingContent = { Icon(icon("ic_microphone"), null, Modifier.size(18.dp)) })
            },
        )
    }
}

@Composable
private fun BarAction(icon: Painter, label: String, onClick: () -> Unit) {
    IconButton(onClick = onClick, size = IconButtonDefaults.Small,
        colors = IconButtonDefaults.iconButtonColors(containerColor = Color.Transparent,
            contentColor = PicoTheme.colorScheme.labelPrimary)) {
        Icon(painter = icon, contentDescription = label, modifier = Modifier.size(18.dp))
    }
}

@Composable
private fun Destinations(labels: List<String>, initialIndex: Int) {
    var selected by remember { mutableIntStateOf(initialIndex) }
    Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
        labels.forEachIndexed { index, label ->
            Text(label, modifier = Modifier.selectable(selected == index, onClick = { selected = index })
                .padding(horizontal = 10.dp, vertical = 8.dp), fontWeight = FontWeight.SemiBold,
                color = if (selected == index) PicoTheme.colorScheme.labelPrimary else PicoTheme.colorScheme.labelSecondary)
        }
    }
}
