package com.example.appreference.toggleiconbutton

import androidx.compose.runtime.*
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*

@Composable
fun Toggle(checked: Boolean, onChange: (Boolean) -> Unit, painter: Painter) {
    // Minimal API example: omitted size uses Min (38x32), unlike IconButton's Regular.
    // For coordinated peers, see MixedIconActions in ../IconButton/Examples.kt.
    ToggleIconButton(checked = checked, onCheckedChange = onChange) {
        Icon(painter = painter, contentDescription = "Notifications", modifier = Modifier.size(16.dp))
    }
}

@Composable
fun FavoriteTrack(checked: Boolean, setFavorite: (Boolean) -> Unit, icon: Painter) {
    ToggleIconButton(
        checked = checked,
        onCheckedChange = setFavorite,
        colors = ToggleIconButtonDefaults.toggleIconButtonColors(
            uncheckedContainerColor = Color.Transparent,
            uncheckedContentColor = Color(0xFFFFFFFF),
            checkedContainerColor = Color.Transparent,
            checkedContentColor = Color(0xFFFFD3DB),
        ),
    ) { Icon(icon, "Favorite track", Modifier.size(16.dp)) }
}

@Composable
fun ListeningQueue(heart: Painter, filledHeart: Painter) {
    var favorite by remember { mutableStateOf(false) }
    Row(
        modifier = Modifier.fillMaxWidth().background(Color(0xFF382C3B), androidx.compose.foundation.shape.RoundedCornerShape(12.dp)).padding(16.dp),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Text("Midnight session", style = PicoTheme.typography.titleSmall, color = Color(0xFFFFF1EB))
        FavoriteTrack(favorite, { favorite = it }, if (favorite) filledHeart else heart)
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun BasicToggleIconButtons(bell: Painter) {
    Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Text("Sizes")
        FlowRow(horizontalArrangement = Arrangement.spacedBy(24.dp)) {
            BellSample(bell, "Default · 38×32")
            BellSample(bell, "Small · 46×40", ToggleIconButtonDefaults.Small, 18)
            BellSample(bell, "Regular · 56×48", ToggleIconButtonDefaults.Regular, 20)
            BellSample(bell, "Max · 66×56", ToggleIconButtonDefaults.Max, 24)
        }
        Text("Initial states")
        FlowRow(horizontalArrangement = Arrangement.spacedBy(24.dp)) {
            BellSample(bell, "Off")
            BellSample(bell, "On", initiallyChecked = true)
            BellSample(bell, "Disabled", enabled = false)
        }
    }
}

@Composable
private fun BellSample(
    bell: Painter, caption: String, size: ButtonSize = ToggleIconButtonDefaults.Min,
    iconDp: Int = 16, initiallyChecked: Boolean = false, enabled: Boolean = true,
) {
    var checked by remember { mutableStateOf(initiallyChecked) }
    Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(8.dp)) {
        ToggleIconButton(checked = checked, onCheckedChange = { checked = it }, size = size, enabled = enabled) {
            Icon(bell, "Notifications", Modifier.size(iconDp.dp))
        }
        Text(caption, style = PicoTheme.typography.labelMedium)
    }
}
