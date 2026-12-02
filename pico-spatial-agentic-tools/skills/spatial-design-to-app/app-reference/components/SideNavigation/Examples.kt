package com.example.appreference.sidenavigation

import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.draw.clip
import androidx.compose.foundation.Image
import androidx.compose.foundation.border
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*
import com.pico.spatial.ui.design.windows.*


@Composable
fun Navigation(selected: String, onSelect: (String) -> Unit,
    booksIcon: Painter, photosIcon: Painter, favoritesIcon: Painter, albumsIcon: Painter,
    iconSize: Dp = 20.dp,
    globalSearch: (@Composable () -> Unit)? = null,
    subtitle: String? = null) {
    // The full-height sidebar/page recommendation; explicit design dimensions take precedence.
    SideNavigation(modifier = Modifier.width(316.dp).fillMaxHeight(), header = {
        Column {
            Box(Modifier.fillMaxWidth().height(96.dp).padding(start = 8.dp),
                contentAlignment = Alignment.CenterStart) {
                // SideNavigation owns horizontal 24dp and the header text style/color.
                Column {
                    Text("Library", maxLines = 1)
                    subtitle?.let {
                        Text(it, style = PicoTheme.typography.labelMedium,
                            color = PicoTheme.colorScheme.labelSecondary, maxLines = 1)
                    }
                }
            }
            if (globalSearch != null) {
                // Supply a SearchField with Modifier.fillMaxWidth() (268dp here).
                globalSearch()
                Spacer(Modifier.height(28.dp)) // Only the global-search variant owns this gap.
            }
        }
    }) {
        Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
            // This group has no title. The header owns the gap below search.
            NavigationItemWithIcon(
                label = "Books", icon = booksIcon, iconSize = iconSize,
                selected = selected == "books", onSelect = { onSelect("books") },
            )
            NavigationItemWithIcon(
                label = "Photos", icon = photosIcon, iconSize = iconSize,
                selected = selected == "photos", onSelect = { onSelect("photos") },
            )
        }
        SideNavigationSection(title = { Text("Collections") }) {
            // Sibling spacing belongs to the parent, not each selected item's surface.
            Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                listOf(Triple("favorites", "Favorites", favoritesIcon),
                    Triple("albums", "Albums", albumsIcon)).forEach { (id, label, icon) ->
                    NavigationItemWithIcon(label = label, icon = icon, iconSize = iconSize,
                        selected = selected == id, onSelect = { onSelect(id) })
                }
            }
        }
    }
}

@Composable
fun FilledIconNavigation(readingListIcon: Painter, selected: Boolean, onSelect: () -> Unit) {
    SideNavigation(modifier = Modifier.width(316.dp).padding(vertical = 16.dp)) {
        NavigationItemWithIcon(
            label = "Reading list",
            icon = readingListIcon,
            iconSize = 20.dp,
            selected = selected,
            onSelect = onSelect,
            iconBackground = Color(0x99C0D1FF),
        )
    }
}

@Composable
fun TextOnlyNavigation(selected: String, onSelect: (String) -> Unit) {
    SideNavigation(
        modifier = Modifier.width(316.dp).fillMaxHeight(),
        header = {
            Box(
                modifier = Modifier.fillMaxWidth().height(96.dp).padding(start = 16.dp),
                contentAlignment = Alignment.CenterStart,
            ) {
                // Match the text-only item's visible start inside SideNavigation's 24dp inset.
                Text("Library", maxLines = 1)
            }
        },
    ) {
        Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
            listOf("photos" to "Photos", "albums" to "Albums").forEach { (id, label) ->
                SideNavigationItem(
                    selected = selected == id,
                    contentPadding = PaddingValues(
                        start = 16.dp,
                        top = 8.dp,
                        end = 8.dp,
                        bottom = 8.dp,
                    ),
                    modifier = Modifier.heightIn(min = 48.dp).clickable { onSelect(id) },
                ) {
                    Text(label)
                }
            }
        }
    }
}

@Composable
fun NavigationItemWithIcon(label: String, icon: Painter, iconSize: Dp,
    selected: Boolean, onSelect: () -> Unit, iconBackground: Color? = null,
    colors: SideNavigationItemColors = SideNavigationItemDefaults.colors()) {
    // Load the exact delivered artwork; size comes from the accepted design.
    SideNavigationItem(
        selected = selected,
        colors = colors,
        leading = {
            Box(
                modifier = Modifier.sizeIn(minWidth = 32.dp, minHeight = 32.dp)
                    .background(iconBackground ?: Color.Transparent, CircleShape),
                contentAlignment = Alignment.Center,
            ) {
                // The label names the destination; the icon inherits the slot's state tint.
                Icon(painter = icon, contentDescription = null, modifier = Modifier.size(iconSize))
            }
        },
        contentPadding = PaddingValues(8.dp),
        horizontalArrangement = Arrangement.spacedBy(4.dp),
        modifier = Modifier.heightIn(min = 48.dp).clickable(onClick = onSelect),
    ) {
        Text(label)
    }
}

@Composable
fun ColoredNavigationItem(label: String, selected: Boolean,
    normalBackground: Color, normalForeground: Color,
    selectedBackground: Color, selectedForeground: Color, onSelect: () -> Unit) {
    SideNavigationItem(
        selected = selected,
        modifier = Modifier.clickable(onClick = onSelect),
        colors = SideNavigationItemDefaults.colors(
            unselectedContainerColor = normalBackground,
            unselectedContentColor = normalForeground,
            selectedContainerColor = selectedBackground,
            selectedContentColor = selectedForeground,
        ),
    ) {
        // Use the same selected state for navigation behavior and appearance.
        Text(label)
    }
}

@Composable
fun SpacingOnlyNavigation(selected: String, onSelect: (String) -> Unit,
    photos: Painter, albums: Painter, favorites: Painter, books: Painter) {
    SideNavigation(modifier = Modifier.width(316.dp), header = {
        Box(Modifier.height(96.dp).padding(start = 8.dp), contentAlignment = Alignment.CenterStart) {
            Text("Library")
        }
    }) {
        Column(verticalArrangement = Arrangement.spacedBy(32.dp)) {
            for (group in listOf(listOf("Photos" to photos, "Albums" to albums),
                listOf("Favorites" to favorites, "Books" to books))) {
                Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    for ((label, icon) in group) {
                        val id = label.lowercase()
                        NavigationItemWithIcon(label, icon, 20.dp, selected == id, { onSelect(id) })
                    }
                }
            }
        }
    }
}

@Composable
fun ColorOnlyLibrary(books: Painter, photos: Painter) {
    var selected by rememberSaveable { mutableStateOf("Books") }
    SideNavigation(
        modifier = Modifier.width(316.dp).background(Color(0xFFDDE9DB), RoundedCornerShape(16.dp))
            .padding(bottom = 16.dp),
        headerColor = Color(0xFF234738),
        header = {
            Box(Modifier.height(96.dp).padding(start = 8.dp), contentAlignment = Alignment.CenterStart) {
                Text("Library")
            }
        },
    ) {
        val colors = SideNavigationItemDefaults.colors(
            selectedContainerColor = Color(0xFF315943), selectedContentColor = Color.White,
            unselectedContentColor = Color(0xFF274431),
        )
        Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
            for ((label, icon) in listOf("Books" to books, "Photos" to photos)) {
                NavigationItemWithIcon(label, icon, 20.dp, selected == label,
                    { selected = label }, colors = colors)
            }
        }
    }
}

@Composable
fun PrintStudio(inkSample: Painter, paperSample: Painter) {
    var destination by rememberSaveable { mutableStateOf("paper-stocks") }
    val ink = Color(0xFF482E22)
    Row(Modifier.fillMaxWidth().heightIn(min = 300.dp).height(IntrinsicSize.Min)
        .background(Color(0xFFFFFAF0), RoundedCornerShape(20.dp)).clip(RoundedCornerShape(20.dp))) {
        SideNavigation(
            modifier = Modifier.width(316.dp).fillMaxHeight().background(Color(0xFFF1E2CE)),
            headerColor = ink,
            header = {
                Box(Modifier.height(96.dp).padding(start = 8.dp), contentAlignment = Alignment.CenterStart) {
                    Text("Print studio")
                }
            },
        ) {
            SideNavigationSection(
                title = { Text("Materials") }, sectionColor = Color(0xFF77533E),
                contentPadding = PaddingValues(0.dp),
                titlePadding = PaddingValues(start = 16.dp, end = 8.dp, bottom = 14.dp),
            ) {
                val colors = SideNavigationItemDefaults.colors(
                    selectedContainerColor = Color(0xFF583527), selectedContentColor = Color(0xFFFFF6E7),
                    unselectedContentColor = Color(0xFF4E3427),
                )
                Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    for (value in listOf("paper-stocks", "ink-swatches")) {
                        val isPaper = value == "paper-stocks"
                        SideNavigationItem(
                            selected = destination == value,
                            modifier = Modifier.heightIn(min = 48.dp).clickable { destination = value },
                            shape = RoundedCornerShape(8.dp),
                            horizontalArrangement = Arrangement.spacedBy(4.dp),
                            contentPadding = PaddingValues(8.dp),
                            colors = colors,
                            leading = {
                                Image(if (isPaper) paperSample else inkSample, null, Modifier.size(32.dp))
                            },
                        ) { Text(if (isPaper) "Paper stocks" else "Ink swatches") }
                    }
                }
            }
        }
        val paper = destination == "paper-stocks"
        Column(Modifier.weight(1f).padding(start = 32.dp, end = 32.dp, bottom = 32.dp)) {
            Box(Modifier.height(96.dp), contentAlignment = Alignment.CenterStart) {
                Text(if (paper) "Paper stocks" else "Ink swatches", style = PicoTheme.typography.headlineLarge, color = ink)
            }
            val shape = RoundedCornerShape(16.dp)
            ListItem(
                headlineContent = { Text(if (paper) "Paper stock" else "Vermilion") },
                supportingContent = { Text(if (paper) "Warm white cotton" else "Spot ink on cotton") },
                trailingContent = { Text(if (paper) "300 gsm" else "Ink 04") },
                leadingContent = {
                    Image(if (paper) paperSample else inkSample, null, Modifier.size(64.dp))
                },
                colors = ListItemDefaults.listItemColors(
                    backgroundColor = Color(0xFFFAEBD5), headlineColor = ink,
                    supportingColor = Color(0xFF704C3B), trailingColor = Color(0xFF78351F),
                ),
                padding = PaddingValues(16.dp), shape = shape,
                modifier = Modifier.border(1.dp, Color(0xFFBC9379), shape),
            )
        }
    }
}
