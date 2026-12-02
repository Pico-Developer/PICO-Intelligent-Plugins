package com.example.appreference.stereoimage

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.PicoTheme
import com.pico.spatial.ui.design.Text
import com.pico.spatial.ui.design.stereoImage.StereoImage
import com.pico.spatial.ui.design.stereoImage.TextureLayout

@Composable
fun Stereo(assetUri: String, layout: TextureLayout, modifier: Modifier = Modifier) {
    StereoImage(assetUri, layout, modifier.width(240.dp).aspectRatio(12f / 7f))
}

@Composable
fun CalibrationPair(gridUri: String) {
    // design-node: calibration-pair
    Stereo(gridUri, TextureLayout.SideBySide,
        Modifier.semantics { contentDescription = "Three depth targets on a blue grid" })
}

@Composable
fun DarkroomCalibration(amberGridUri: String) {
    Column(
        Modifier.background(Color(0xFF2B2028)).padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        Text("Amber alignment target", style = PicoTheme.typography.titleSmall, color = Color(0xFFF8D7AD))
        // design-node: darkroom-pair
        Stereo(amberGridUri, TextureLayout.TopAndBottom,
            Modifier.semantics { contentDescription = "Three depth targets on an amber-toned grid" })
    }
}
