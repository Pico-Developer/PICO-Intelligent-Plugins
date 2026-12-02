package com.example.appreference.badge

import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*

@Composable
fun BasicBadge() {
    Badge { Text("New") }
}

@Composable
fun VerifiedBadge(checkIcon: Painter) {
    Badge(
        badgeSize = BadgeDefaults.Regular,
        radius = 6.dp,
        badgeColor = BadgeDefaults.badgeColors(
            backgroundColor = Color(0xFFDFF5A0),
            contentColor = Color(0xFF193828),
        ),
    ) {
        Icon(painter = checkIcon, contentDescription = null, modifier = Modifier.size(12.dp))
        Spacer(Modifier.width(4.dp))
        Text("Verified guide")
    }
}

@Composable
fun CountBadge(count: Int) {
    NumberBadge(number = count)
}

@Composable
fun DotIndicator() {
    DotBadge()
}
