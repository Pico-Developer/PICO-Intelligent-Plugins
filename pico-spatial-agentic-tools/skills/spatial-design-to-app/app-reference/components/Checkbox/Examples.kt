package com.example.appreference.checkbox

import androidx.compose.runtime.*
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*
import com.pico.spatial.ui.design.windows.*
import androidx.compose.ui.state.ToggleableState

@Composable
fun Checks(checked: Boolean, onChecked: (Boolean) -> Unit, state: ToggleableState, onClick: () -> Unit) {
    Checkbox(checked = checked, onCheckedChange = onChecked)
    TriStateCheckbox(state = state, onClick = onClick)
}

@Composable
fun AlbumCaptions(includeCaptions: Boolean, setIncludeCaptions: (Boolean) -> Unit) {
    Checkbox(
        checked = includeCaptions,
        onCheckedChange = setIncludeCaptions,
        colors = CheckBoxDefaults.checkboxColors(
            backgroundColor = Color(0xFF714631),
            contentColor = Color.White,
            borderColor = Color(0xFF86573B),
        ),
    )
}
