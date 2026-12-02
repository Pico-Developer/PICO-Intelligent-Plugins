package com.example.appreference.capabilities

import androidx.compose.animation.animateColorAsState
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import com.pico.spatial.ui.foundation.vibrant.Vibrant
import com.pico.spatial.ui.foundation.vibrant.animateColorVibrantAsState
import com.pico.spatial.ui.foundation.vibrant.vibrantEffect
import com.pico.spatial.ui.foundation.vibrant.withVibrant

// Pass accepted app colors and layout; keep animated colors free of Vibrant encoding.
@Composable
fun AnimatedVibrantSurface(targetColor: Color, vibrant: Vibrant, modifier: Modifier = Modifier,
    content: @Composable () -> Unit) {
    val color by animateColorAsState(targetColor)
    Box(modifier.vibrantEffect(vibrant).background(color)) { content() }
}

// Both app colors use the same tier. Do not pass the Color.Vibrant sentinel.
@Composable
fun SameTierVibrantSurface(active: Boolean, activeColor: Color, inactiveColor: Color,
    modifier: Modifier = Modifier, content: @Composable () -> Unit) {
    val color by animateColorVibrantAsState(
        targetValue = (if (active) activeColor else inactiveColor).withVibrant(Vibrant.Dark),
    )
    Box(modifier.background(color)) { content() }
}
