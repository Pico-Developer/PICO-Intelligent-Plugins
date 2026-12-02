package com.example.appreference.textarea

import androidx.compose.runtime.*
import androidx.compose.ui.graphics.Color
import androidx.compose.foundation.background
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.layout.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*



@Composable
fun Input(value: String, onChange: (String) -> Unit) {
    // design-node: basic-note
    TextArea(value = value, onValueChange = onChange,
        modifier = Modifier.semantics { contentDescription = "Note" },
        placeholder = { Text("Write a note") })
}

@Composable
fun NoteWithLineBounds(initialValue: String, supporting: String?, label: String, showScrollIndicator: Boolean = false) {
    var note by remember(initialValue) { mutableStateOf(initialValue) }
    TextArea(
        value = note, onValueChange = { note = it }, modifier = Modifier.width(320.dp).semantics { contentDescription = label },
        minLines = 3, maxLines = 6, showScrollIndicator = showScrollIndicator,
        placeholder = if (initialValue.isEmpty()) ({ Text("Add workshop notes") }) else null,
        supportingText = supporting?.let { { Text(it) } },
    )
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun NoteExamples() {
    FlowRow(horizontalArrangement = Arrangement.spacedBy(24.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {
        NoteWithLineBounds("", "Press Enter to add a line.", "Workshop notes")
        NoteWithLineBounds(
            listOf("Workshop agenda", "Review the prototype", "Collect feedback", "Sketch alternatives",
                "Compare proposals", "Choose a direction", "Build a prototype", "Try it with the team").joinToString("\n"),
            supporting = null, label = "Workshop agenda", showScrollIndicator = true,
        )
        RequiredHandoffNote()
    }
}

@Composable
fun RequiredHandoffNote() {
    var note by remember { mutableStateOf("") }
    val missing = note.isBlank()
    TextArea(
        value = note, onValueChange = { note = it }, isError = missing,
        modifier = Modifier.width(320.dp).semantics { contentDescription = "Handoff note" },
        placeholder = { Text("Write a handoff note") },
        supportingText = { Text(if (missing) "A handoff note is required." else "Included in the handoff.") },
    )
}

@Composable
fun FieldJournal() {
    var note by remember { mutableStateOf("") }
    val ink = Color(0xFFF1F4DC)
    Column(
        Modifier.widthIn(max = 360.dp).fillMaxWidth().background(Color(0xFF344B38), RoundedCornerShape(12.dp)).padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        Text("Marsh survey · Observations", color = ink)
        // design-node: journal-note
        TextArea(
            modifier = Modifier.fillMaxWidth().semantics { contentDescription = "Wildlife observations" },
            value = note, onValueChange = { note = it }, minLines = 3, maxLines = 6,
            placeholder = { Text("Record a sighting") },
            colors = TextFieldDefaults.textFieldColors(
                backgroundColor = Color(0xFFE5EDE2), focusedColor = Color(0xFFD4E5D1),
                textColor = Color(0xFF233C2C), placeholderColor = Color(0xFF46604F),
            ),
        )
    }
}
