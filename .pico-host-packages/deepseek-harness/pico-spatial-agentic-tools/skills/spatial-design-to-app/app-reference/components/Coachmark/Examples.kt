package com.example.appreference.coachmark

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.runtime.*
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*
import com.pico.spatial.ui.design.windows.*

@Composable
fun Teaching(show: Boolean, onDismiss: () -> Unit, onTarget: () -> Unit) {
    CoachmarkBox(showCoachmark = show, coachmark = {
        SimpleCoachmark(text = { Text("Use this command") },
            button = { Button(onClick = onDismiss) { Text("Got it") } })
    }) { Button(onClick = onTarget) { Text("Command") } }
}

@Composable
fun OrionGuide(beltChart: @Composable () -> Unit) {
    var show by remember { mutableStateOf(true) }
    val gold = ButtonDefaults.buttonColors(
        containerColor = Color(0xFFF2CF89), contentColor = Color(0xFF32281A),
    )
    CoachmarkBox(showCoachmark = show, direction = CoachmarkDirection.Below, coachmark = {
        RichCoachmark(
            backgroundColor = Color(0xFF17283B), cornerSize = 12.dp,
            title = {
                Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    beltChart()
                    Text("Find Orion’s belt", color = Color(0xFFFFF4DB))
                }
            },
            content = { Text("Follow the three gold stars in a line.", color = Color(0xFFCBD8E7)) },
            buttons = {
                Button(onClick = { show = false }, size = ButtonDefaults.Min, colors = gold) {
                    Text("Got it")
                }
            },
        )
    }) {
        Button(onClick = { show = true }, size = ButtonDefaults.Small, colors = gold) {
            Text("Constellation lines")
        }
    }
}

@Composable
fun TrimGuide(waveform: @Composable () -> Unit, closeIcon: @Composable () -> Unit) {
    var show by remember { mutableStateOf(true) }
    CoachmarkBox(showCoachmark = show, direction = CoachmarkDirection.Below, coachmark = {
        ImageCoachmark(
            backgroundColor = Color(0xFFF3EDE1), cornerSize = 12.dp, padding = 0.dp, image = waveform,
            button = {
                IconButton(
                    onClick = { show = false }, size = IconButtonDefaults.Min,
                    colors = IconButtonDefaults.iconButtonColors(
                        containerColor = Color(0xFF363941), contentColor = Color.White,
                    ), content = closeIcon,
                )
            },
        )
    }) {
        Button(
            onClick = { show = true }, size = ButtonDefaults.Small,
            colors = ButtonDefaults.buttonColors(
                containerColor = Color(0xFFFFAC92), contentColor = Color(0xFF39241F),
            ),
        ) { Text("Trim end") }
    }
}
