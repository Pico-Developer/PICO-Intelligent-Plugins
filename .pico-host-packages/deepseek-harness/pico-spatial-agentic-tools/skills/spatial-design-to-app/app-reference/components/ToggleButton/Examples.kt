package com.example.appreference.togglebutton

import androidx.compose.runtime.*
import androidx.compose.foundation.background
import androidx.compose.foundation.shape.CutCornerShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.layout.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*

@Composable
fun Toggle(checked: Boolean, onChange: (Boolean) -> Unit, label: String) {
    ToggleButton(checked = checked, onCheckedChange = onChange) { Text(label) }
}

@Composable
fun MixerMute(checked: Boolean, setMixerMuted: (Boolean) -> Unit, icon: Painter) {
    ToggleButton(
        checked = checked,
        onCheckedChange = setMixerMuted,
        shape = CutCornerShape(6.dp),
        gap = 6.dp,
        colors = ToggleButtonDefaults.toggleButtonColors(
            uncheckedContainerColor = Color(0xFF365D52),
            uncheckedContentColor = Color(0xFFFFFFFF),
            checkedContainerColor = Color(0xFF753843),
            checkedContentColor = Color(0xFFFFF2ED),
        ),
        leadingIcon = { Icon(icon, null, Modifier.size(16.dp)) },
    ) { Text("Mute") }
}

@Composable
fun MixerMuteRow(liveMic: Painter, mutedMic: Painter) {
    var muted by remember { mutableStateOf(false) }
    Row(
        modifier = Modifier.fillMaxWidth()
            .background(Color(0xFFF2E7E9), RoundedCornerShape(12.dp))
            .padding(16.dp),
        horizontalArrangement = Arrangement.spacedBy(24.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Text(if (muted) "Microphone muted" else "Microphone live",
            modifier = Modifier.weight(1f), color = Color(0xFF452C32))
        MixerMute(muted, { muted = it }, if (muted) mutedMic else liveMic)
    }
}

@Composable
fun BasicToggles() {
    Column(verticalArrangement = Arrangement.spacedBy(24.dp)) {
        Row(horizontalArrangement = Arrangement.spacedBy(24.dp)) {
            BoldSample("Default · 32dp")
            BoldSample("Small · 40dp", size = ToggleButtonDefaults.Small)
            BoldSample("Max · 56dp", size = ToggleButtonDefaults.Max)
        }
        Row(horizontalArrangement = Arrangement.spacedBy(24.dp)) {
            BoldSample("Initially off")
            BoldSample("Initially on", initiallyChecked = true)
            BoldSample("Disabled", enabled = false)
        }
    }
}

@Composable
private fun BoldSample(caption: String, size: ButtonSize = ToggleButtonDefaults.Min,
    initiallyChecked: Boolean = false, enabled: Boolean = true) {
    var checked by remember { mutableStateOf(initiallyChecked) }
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        ToggleButton(checked = checked, onCheckedChange = { checked = it }, size = size, enabled = enabled,
            colors = ToggleButtonDefaults.toggleButtonColors(
                uncheckedContainerColor = Color(0xFF52667A), uncheckedContentColor = Color.White,
                checkedContainerColor = Color(0xFF23354D), checkedContentColor = Color.White,
            )) {
            Text("Bold")
        }
        Text(caption, style = PicoTheme.typography.labelSmall)
    }
}

@Composable
fun ReaderHighlight() {
    var highlighted by remember { mutableStateOf(false) }
    val ink = Color(0xFF302B22)
    val yellow = Color(0xFFF3CF56)
    Column(modifier = Modifier.fillMaxWidth().background(Color(0xFFF7F2E6), RoundedCornerShape(12.dp)).padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp)) {
        ToggleButton(checked = highlighted, onCheckedChange = { highlighted = it },
            shape = RoundedCornerShape(8.dp),
            colors = ToggleButtonDefaults.toggleButtonColors(
                uncheckedContainerColor = Color.White, uncheckedContentColor = ink,
                checkedContainerColor = yellow, checkedContentColor = ink,
            )) { Text("Highlight") }
        Text("The last light caught the edge of the page.", color = ink,
            fontFamily = androidx.compose.ui.text.font.FontFamily.Serif,
            modifier = Modifier.background(if (highlighted) yellow else Color.Transparent))
    }
}
