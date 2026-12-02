package com.example.appreference.searchfield

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*

@Composable
fun Input(value: String, onChange: (String) -> Unit, onSearch: (String) -> Unit) {
    SearchField(value = value, onValueChange = onChange, onSearch = onSearch, placeholder = {
        Text("Search guides", maxLines = 1, softWrap = false,
            overflow = TextOverflow.Ellipsis)
    })
}

@Composable
fun GuideSearch() {
    var query by rememberSaveable { mutableStateOf("") }
    var submitted by rememberSaveable { mutableStateOf("") }
    val guides = listOf("Field guide", "Travel guide", "Print guide")
    Column {
        Input(query, { query = it }, { submitted = it })
        Text(matchingNames(guides, submitted))
    }
}

@Composable
fun DisabledSearch() {
    SearchField(value = "Field guide", onValueChange = {}, onSearch = {}, enabled = false)
}

private fun matchingNames(names: List<String>, query: String): String =
    names.filter { it.contains(query.trim(), ignoreCase = true) }.joinToString(" · ").ifEmpty { "No matches" }

@Composable
fun HerbariumSearch(leaf: Painter) {
    var query by rememberSaveable { mutableStateOf("") }
    var submitted by rememberSaveable { mutableStateOf("") }
    val specimens = listOf("Maidenhair fern", "Silver birch", "Field maple")
    Column(
        modifier = Modifier.widthIn(max = 420.dp).fillMaxWidth()
            .background(Color(0xFFF6EEDD), RoundedCornerShape(12.dp)).padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        Text("Specimen index", style = PicoTheme.typography.titleLarge, color = Color(0xFF253D31))
        SearchField(
            value = query, onValueChange = { query = it }, onSearch = { submitted = it },
            placeholder = { Text("Find a specimen", maxLines = 1, softWrap = false, overflow = TextOverflow.Ellipsis) },
            leadingContent = { Icon(leaf, null, Modifier.size(20.dp), tint = Color(0xFF315C40)) },
            cornerRadius = 12.dp,
            colors = SearchFieldDefaults.searchFieldColors(
                textColor = Color(0xFF19392C), placeholderColor = Color(0xFF425C4B),
                backgroundColor = Color(0xFFDCE6D7), focusedColor = Color(0xFFCBDCC8),
            ),
        )
        Text(matchingNames(specimens, submitted), color = Color(0xFF314A3C))
    }
}
