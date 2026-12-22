package com.pico.spatial.ui.demos.modules.sidenavigation

import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.IntrinsicSize
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.Icon
import com.pico.spatial.ui.design.IconButton
import com.pico.spatial.ui.design.IconButtonDefaults
import com.pico.spatial.ui.design.ListItem
import com.pico.spatial.ui.design.ListItemDefaults
import com.pico.spatial.ui.design.LocalContentColor
import com.pico.spatial.ui.design.PicoTheme
import com.pico.spatial.ui.design.SearchField
import com.pico.spatial.ui.design.SideNavigation
import com.pico.spatial.ui.design.SideNavigationItem
import com.pico.spatial.ui.design.SideNavigationItemColors
import com.pico.spatial.ui.design.SideNavigationItemDefaults
import com.pico.spatial.ui.design.SideNavigationSection
import com.pico.spatial.ui.design.Text

// Appearance from the basic Preview examples, not new SDK defaults.
private val GroupedIconBackground = Color(0x99C0D1FF)

// Preview: Simple grouping, no Section Header (#grouped-example).
@Composable
fun Navigation(
    selected: String,
    onSelect: (String) -> Unit,
    photos: Painter,
    albums: Painter,
    favorites: Painter,
    books: Painter,
) {
    SideNavigation(
        modifier =
            Modifier.width(316.dp)
                .background(Color(0xFFDADDE0), RoundedCornerShape(16.dp))
                .padding(bottom = 16.dp),
        header = {
            Box(
                Modifier.fillMaxWidth().height(96.dp).padding(start = 8.dp),
                contentAlignment = Alignment.CenterStart,
            ) {
                Text("Library")
            }
        },
    ) {
        Column(verticalArrangement = Arrangement.spacedBy(32.dp)) {
            for (group in
                listOf(
                    listOf("Photos" to photos, "Albums" to albums),
                    listOf("Favorites" to favorites, "Books" to books),
                )) {
                Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    for ((label, icon) in group) {
                        val id = label.lowercase()
                        NavigationItemWithIcon(
                            label,
                            icon,
                            20.dp,
                            selected == id,
                            { onSelect(id) },
                            iconBackground = GroupedIconBackground,
                        )
                    }
                }
            }
        }
    }
}

// Preview: With search and Section Header (#plan-example).
@Composable
fun WithSearchAndSectionHeader(
    selected: String,
    onSelect: (String) -> Unit,
    booksIcon: Painter,
    photosIcon: Painter,
    favoritesIcon: Painter,
    albumsIcon: Painter,
    searchIcon: Painter,
) {
    var query by rememberSaveable { mutableStateOf("") }
    // The full-height sidebar/page recommendation; explicit design dimensions take precedence.
    SideNavigation(
        modifier =
            Modifier.width(316.dp)
                .fillMaxHeight()
                .background(Color(0xFFDADDE0), RoundedCornerShape(16.dp))
                .padding(bottom = 16.dp),
        header = {
            Column {
                Box(
                    Modifier.fillMaxWidth().height(96.dp).padding(start = 8.dp),
                    contentAlignment = Alignment.CenterStart,
                ) {
                    // SideNavigation owns horizontal 24dp and the header text style/color.
                    Text("Library", maxLines = 1)
                }
                // Global search fills the available content width (268dp here).
                SearchField(
                    value = query,
                    onValueChange = { query = it },
                    onSearch = { query = it },
                    modifier = Modifier.fillMaxWidth(),
                    placeholder = { Text("Search all collections", maxLines = 1) },
                    leadingContent = {
                        // Use the delivered ic_search.svg, matching the Preview's explicit
                        // resource.
                        Icon(
                            searchIcon,
                            contentDescription = null,
                            modifier = Modifier.size(20.dp),
                            tint = PicoTheme.colorScheme.labelQuaternary,
                        )
                    },
                )
                Spacer(Modifier.height(28.dp)) // The header owns the gap below global search.
            }
        },
    ) {
        val queryText = query.trim()
        val firstItems =
            listOf(Triple("books", "Books", booksIcon), Triple("photos", "Photos", photosIcon))
                .filter { it.second.contains(queryText, ignoreCase = true) }
        Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
            // This group has no title. The header owns the gap below search.
            firstItems.forEach { (id, label, icon) ->
                NavigationItemWithIcon(label, icon, 20.dp, selected == id, { onSelect(id) })
            }
        }
        val collections =
            listOf(
                    Triple("favorites", "Favorites", favoritesIcon),
                    Triple("albums", "Albums", albumsIcon),
                )
                .filter { it.second.contains(queryText, ignoreCase = true) }
        if (collections.isNotEmpty()) {
            SideNavigationSection(title = { Text("Collections") }) {
                // Sibling spacing belongs to the parent, not each selected item's surface.
                Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    collections.forEach { (id, label, icon) ->
                        NavigationItemWithIcon(label, icon, 20.dp, selected == id, { onSelect(id) })
                    }
                }
            }
        }
    }
}

// Preview: No Leading Icon, includes secondary navigation (#text-only-example).
@Composable
fun NoLeadingIconWithSecondaryNavigation(
    selected: String,
    onSelect: (String) -> Unit,
    arrowDown: Painter,
    arrowRight: Painter,
) {
    var photosExpanded by rememberSaveable { mutableStateOf(true) }
    SideNavigation(
        modifier =
            Modifier.width(316.dp)
                .fillMaxHeight()
                .background(Color(0xFFDADDE0), RoundedCornerShape(16.dp))
                .padding(bottom = 16.dp),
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
            TextOnlyNavigationItem(
                "Photos",
                selected == "photos",
                { onSelect("photos") },
                trailing = {
                    // The button changes visibility independently of destination selection.
                    IconButton(
                        onClick = { photosExpanded = !photosExpanded },
                        size = IconButtonDefaults.Min,
                        colors =
                            IconButtonDefaults.iconButtonColors(
                                containerColor = Color.Transparent,
                                contentColor = LocalContentColor.current,
                            ),
                        modifier =
                            Modifier.semantics {
                                stateDescription = if (photosExpanded) "Expanded" else "Collapsed"
                            },
                    ) {
                        Icon(
                            if (photosExpanded) arrowDown else arrowRight,
                            contentDescription =
                                if (photosExpanded) {
                                    "Collapse photo destinations"
                                } else {
                                    "Expand photo destinations"
                                },
                            modifier = Modifier.size(20.dp),
                        )
                    }
                },
            )
            if (photosExpanded) {
                Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    TextOnlyNavigationItem(
                        "Recent photos",
                        selected == "recent-photos",
                        { onSelect("recent-photos") },
                        secondary = true,
                    )
                    TextOnlyNavigationItem(
                        "Shared photos",
                        selected == "shared-photos",
                        { onSelect("shared-photos") },
                        secondary = true,
                    )
                }
            }
            TextOnlyNavigationItem("Albums", selected == "albums", { onSelect("albums") })
        }
    }
}

@Composable
private fun TextOnlyNavigationItem(
    label: String,
    selected: Boolean,
    onSelect: () -> Unit,
    secondary: Boolean = false,
    trailing: (@Composable BoxScope.() -> Unit)? = null,
) {
    SideNavigationItem(
        selected = selected,
        contentPadding = PaddingValues(start = 16.dp, top = 8.dp, end = 8.dp, bottom = 8.dp),
        modifier = Modifier.heightIn(min = 48.dp).clickable(onClick = onSelect),
        trailing = trailing,
    ) {
        Text(label, fontWeight = if (secondary) FontWeight.Normal else null)
    }
}

@Composable
fun NavigationItemWithIcon(
    label: String,
    icon: Painter,
    iconSize: Dp,
    selected: Boolean,
    onSelect: () -> Unit,
    iconBackground: Color? = null,
    colors: SideNavigationItemColors = SideNavigationItemDefaults.colors(),
) {
    // Load the exact delivered artwork; size comes from the accepted design.
    SideNavigationItem(
        selected = selected,
        colors = colors,
        leading = {
            val iconModifier =
                if (iconBackground != null) {
                    Modifier.size(32.dp)
                        .background(iconBackground, CircleShape)
                        .padding(6.dp)
                } else {
                    Modifier.size(iconSize)
                }
            // The label names the destination; the icon inherits the slot's state tint.
            Icon(painter = icon, contentDescription = null, modifier = iconModifier)
        },
        contentPadding = PaddingValues(8.dp),
        horizontalArrangement = Arrangement.spacedBy(4.dp),
        modifier = Modifier.heightIn(min = 48.dp).clickable(onClick = onSelect),
    ) {
        Text(label)
    }
}

// Preview: Style adaptation · Color only (#palette-example).
@Composable
fun ColorOnly(books: Painter, photos: Painter) {
    var selected by rememberSaveable { mutableStateOf("books") }
    SideNavigation(
        modifier =
            Modifier.width(316.dp)
                .background(Color(0xFFDDE9DB), RoundedCornerShape(16.dp))
                .padding(bottom = 16.dp),
        headerColor = Color(0xFF234738),
        header = {
            Box(
                Modifier.height(96.dp).padding(start = 8.dp),
                contentAlignment = Alignment.CenterStart,
            ) {
                Text("Library")
            }
        },
    ) {
        val colors =
            SideNavigationItemDefaults.colors(
                selectedContainerColor = Color(0xFF315943),
                selectedContentColor = Color.White,
                unselectedContentColor = Color(0xFF274431),
            )
        Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
            for ((id, label, icon) in
                listOf(Triple("books", "Books", books), Triple("photos", "Photos", photos))) {
                NavigationItemWithIcon(
                    label,
                    icon,
                    20.dp,
                    selected == id,
                    { selected = id },
                    colors = colors,
                )
            }
        }
    }
}

// Preview: Style adaptation · Print studio (#titled-example).
@Composable
fun PrintStudio(inkSample: Painter, paperSample: Painter, windowWidth: Dp) {
    var destination by rememberSaveable { mutableStateOf("paper-stocks") }
    // Preview's media query uses the whole window, not the studio's remaining content width.
    val compact = windowWidth <= 740.dp
    val studioModifier =
        Modifier.fillMaxWidth()
            .heightIn(min = 300.dp)
            .background(Color(0xFFFFFAF0), RoundedCornerShape(20.dp))
            .clip(RoundedCornerShape(20.dp))
    if (compact) {
        Column(studioModifier) {
            PrintStudioNavigation(
                destination,
                { destination = it },
                inkSample,
                paperSample,
                Modifier.background(Color(0xFFF1E2CE)).padding(bottom = 16.dp),
            )
            PrintStudioPage(
                destination,
                inkSample,
                paperSample,
                Modifier.fillMaxWidth().padding(start = 16.dp, end = 16.dp, bottom = 32.dp),
            )
        }
    } else {
        Row(studioModifier.height(IntrinsicSize.Min)) {
            PrintStudioNavigation(
                destination,
                { destination = it },
                inkSample,
                paperSample,
                Modifier.fillMaxHeight().background(Color(0xFFF1E2CE)),
            )
            PrintStudioPage(
                destination,
                inkSample,
                paperSample,
                Modifier.weight(1f).padding(start = 32.dp, end = 32.dp, bottom = 32.dp),
            )
        }
    }
}

@Composable
private fun PrintStudioNavigation(
    destination: String,
    onSelect: (String) -> Unit,
    inkSample: Painter,
    paperSample: Painter,
    modifier: Modifier,
) {
    SideNavigation(
        modifier = Modifier.width(316.dp).then(modifier),
        headerColor = Color(0xFF482E22),
        header = {
            Box(
                Modifier.height(96.dp).padding(start = 8.dp),
                contentAlignment = Alignment.CenterStart,
            ) {
                Text("Print studio")
            }
        },
    ) {
        val colors =
            SideNavigationItemDefaults.colors(
                selectedContainerColor = Color(0xFF583527),
                selectedContentColor = Color(0xFFFFF6E7),
                unselectedContentColor = Color(0xFF4E3427),
            )
        Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
            for (value in listOf("paper-stocks", "ink-swatches")) {
                val isPaper = value == "paper-stocks"
                SideNavigationItem(
                    selected = destination == value,
                    modifier = Modifier.heightIn(min = 48.dp).clickable { onSelect(value) },
                    shape = RoundedCornerShape(8.dp),
                    horizontalArrangement = Arrangement.spacedBy(4.dp),
                    contentPadding = PaddingValues(8.dp),
                    colors = colors,
                    leading = {
                        Image(if (isPaper) paperSample else inkSample, null, Modifier.size(32.dp))
                    },
                ) {
                    Text(if (isPaper) "Paper stocks" else "Ink swatches")
                }
            }
        }
    }
}

@Composable
private fun PrintStudioPage(
    destination: String,
    inkSample: Painter,
    paperSample: Painter,
    modifier: Modifier,
) {
    val paper = destination == "paper-stocks"
    val ink = Color(0xFF482E22)
    Column(modifier) {
        Box(Modifier.height(96.dp), contentAlignment = Alignment.CenterStart) {
            Text(
                if (paper) "Paper stocks" else "Ink swatches",
                style = PicoTheme.typography.headlineLarge,
                color = ink,
            )
        }
        val shape = RoundedCornerShape(16.dp)
        ListItem(
            headlineContent = { Text(if (paper) "Paper stock" else "Vermilion") },
            supportingContent = { Text(if (paper) "Warm white cotton" else "Spot ink on cotton") },
            trailingContent = { Text(if (paper) "300 gsm" else "Ink 04") },
            leadingContent = {
                Image(if (paper) paperSample else inkSample, null, Modifier.size(64.dp))
            },
            colors =
                ListItemDefaults.listItemColors(
                    backgroundColor = Color(0xFFFAEBD5),
                    headlineColor = ink,
                    supportingColor = Color(0xFF704C3B),
                    trailingColor = Color(0xFF78351F),
                ),
            padding = PaddingValues(16.dp),
            shape = shape,
            modifier = Modifier.border(1.dp, Color(0xFFBC9379), shape),
        )
    }
}
