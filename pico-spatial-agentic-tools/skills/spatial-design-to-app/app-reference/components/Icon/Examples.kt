package com.example.appreference.icon

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.unit.dp
import coil.ImageLoader
import com.example.appreference.resources.AcceptedMonochromeIcon
import com.pico.spatial.ui.design.Button
import com.pico.spatial.ui.design.Icon
import com.pico.spatial.ui.design.Text

@Composable
fun ShareIcons(share: Painter, onShare: () -> Unit) {
    Row(horizontalArrangement = Arrangement.spacedBy(24.dp), verticalAlignment = Alignment.CenterVertically) {
        Icon(painter = share, contentDescription = "Share")
        Button(onClick = onShare, leadingIcon = { Icon(painter = share, contentDescription = null) }) {
            Text("Share")
        }
    }
}

@Composable
fun SunPadding(sun: Painter) {
    val square = Modifier.size(32.dp).background(Color(0xFFDFE8F1))
    Row(horizontalArrangement = Arrangement.spacedBy(24.dp)) {
        Icon(sun, contentDescription = null, modifier = square)
        Icon(sun, contentDescription = null, modifier = square.padding(4.dp))
    }
}

@Composable
fun SunnyWeather(sun: Painter) {
    Row(
        modifier = Modifier.background(Color(0xFF162B48), RoundedCornerShape(16.dp))
            .padding(horizontal = 24.dp, vertical = 16.dp),
        horizontalArrangement = Arrangement.spacedBy(12.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Icon(sun, contentDescription = null, modifier = Modifier.size(32.dp), tint = Color(0xFFFFD166))
        Text("Sunny", color = Color(0xFFF3F6FA))
    }
}

@Composable
fun CustomWindsock(loader: ImageLoader) {
    AcceptedMonochromeIcon(
        packagedAssetPath = "icons/windsock.svg",
        description = "Windsock",
        loader = loader,
        acceptedTint = Color(0xFF285C78),
    )
}
