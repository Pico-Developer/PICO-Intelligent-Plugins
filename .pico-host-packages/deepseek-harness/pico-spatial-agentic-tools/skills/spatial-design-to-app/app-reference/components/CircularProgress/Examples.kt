package com.example.appreference.circularprogress

import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import com.pico.spatial.ui.design.CircularProgressDefaults
import com.pico.spatial.ui.design.CircularProgressIndicator
import com.pico.spatial.ui.design.SymbolicCircularProgressIndicator

@Composable
fun Progress(value: Float, symbol: @Composable () -> Unit) {
    SymbolicCircularProgressIndicator(progress = { value }, progressSymbol = symbol)
}

@Composable
fun OfflineMapProgress(isSaving: Boolean, downloadProgress: Float?) {
    if (!isSaving) return
    if (downloadProgress == null) {
        CircularProgressIndicator()
    } else {
        CircularProgressIndicator(
            progress = { downloadProgress },
            progressSize = CircularProgressDefaults.Regular,
            colors = CircularProgressDefaults.circleProgressColors(
                backgroundColor = Color(0xFF546F66),
                indicatorColor = Color(0xFFBCF5CA),
            ),
        )
    }
}
