package com.example.appreference.pagecontrol

import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*

@Composable
fun CameraSteps() {
    val steps = listOf("Choose a subject", "Frame the subject", "Set the exposure", "Focus", "Take the photo")
    var index by remember { mutableStateOf(1) }
    Column {
        PageControl(currentIndex = index, totalDots = steps.size, onClickAction = { index = it })
        Text("Step ${index + 1} · ${steps[index]}")
    }
}

@Composable
fun IconPages(sun: Painter) {
    var index by remember { mutableStateOf(1) }
    PageControl(
        currentIndex = index, totalDots = 5, onClickAction = { index = it },
        selectIcon = { Icon(sun, contentDescription = null, modifier = Modifier.size(16.dp)) },
    )
}

@Composable
fun LongPages() {
    var index by remember { mutableStateOf(6) }
    PageControl(currentIndex = index, totalDots = 14, onClickAction = { index = it })
}

@Composable
fun DisabledPages() {
    PageControl(currentIndex = 1, totalDots = 5, onClickAction = {}, enabled = false)
}

@Composable
fun WetlandPostcards(boardwalk: Painter, creekBank: Painter, farBank: Painter) {
    val pages = listOf("Boardwalk" to boardwalk, "Creek Bank" to creekBank, "Far Bank" to farBank)
    var index by rememberSaveable { mutableIntStateOf(0) }
    val (place, image) = pages[index]
    Column(
        Modifier.widthIn(max = 420.dp).fillMaxWidth()
            .clip(RoundedCornerShape(16.dp)).background(Color(0xFF152D30)),
    ) {
        Image(image, contentDescription = null, contentScale = ContentScale.Crop,
            modifier = Modifier.fillMaxWidth().aspectRatio(2f))
        Text(place, modifier = Modifier.padding(start = 16.dp, end = 16.dp, top = 12.dp),
            style = PicoTheme.typography.titleLarge, color = Color(0xFFFFF6DA))
        PageControl(
            currentIndex = index, totalDots = pages.size, onClickAction = { index = it },
            modifier = Modifier.align(Alignment.CenterHorizontally)
                .padding(start = 16.dp, end = 16.dp, top = 4.dp, bottom = 12.dp),
            colors = PageControlDefaults.pageControlColors(
                highLightColor = Color(0xFFFFE59A), normalColor = Color(0xFF71898B),
            ),
        )
    }
}

@Composable
fun ProgressPages(index: Int, count: Int, onPage: (Int) -> Unit, progress: Float) {
    ProgressPageControl(currentIndex = index, totalDots = count, onClickAction = onPage,
        currentProgress = { progress })
}

@Composable
fun MuseumAudioGuide(index: Int, onPage: (Int) -> Unit, currentProgress: () -> Float) {
    Column(
        modifier = Modifier.widthIn(max = 360.dp).fillMaxWidth()
            .background(Color(0xFFF4E8D1), RoundedCornerShape(12.dp)).padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Text("Clay, cloth & ink", style = PicoTheme.typography.titleLarge, color = Color(0xFF4E3026))
        Text("Audio guide · 3 stops", style = PicoTheme.typography.bodySmall, color = Color(0xFF694C3B))
        ProgressPageControl(
            totalDots = 3, currentIndex = index, onClickAction = onPage,
            currentProgress = currentProgress,
            colors = PageControlDefaults.pageControlColors(
                highLightColor = Color(0xFF782E20), normalColor = Color(0xFFA5937C),
            ),
        )
    }
}
