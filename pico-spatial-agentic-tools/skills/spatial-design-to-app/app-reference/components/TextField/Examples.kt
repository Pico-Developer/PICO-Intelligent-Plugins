package com.example.appreference.textfield

import androidx.compose.runtime.*
import androidx.compose.ui.graphics.Color
import androidx.compose.foundation.background
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.layout.*
import androidx.compose.ui.Modifier
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*
import com.pico.spatial.ui.design.windows.*


@Composable
fun Input(value: String, onChange: (String) -> Unit) {
    TextField(value = value, onValueChange = onChange, placeholder = { Text("Enter text") })
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun BasicFields(headset: Painter) {
    var name by remember { mutableStateOf("Studio headset") }
    var label by remember { mutableStateOf("North studio reference headset") }
    var reference by remember { mutableStateOf("Reference pair") }
    var diameter by remember { mutableStateOf("40") }
    val trimmed = label.trim()
    val tooLong = trimmed.codePointCount(0, trimmed.length) > 20
    Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
        TextField(name, { name = it }, placeholder = { Text("Enter a device name") })
        TextField(
            label, { label = it }, modifier = Modifier.width(280.dp), isError = tooLong, showScrollIndicator = true,
            placeholder = { Text("Enter a label") },
            supportingText = { Text(if (tooLong) "Use 20 characters or fewer." else "Up to 20 characters.") },
        )
        FlowRow(horizontalArrangement = Arrangement.spacedBy(24.dp)) {
            Column {
                Text("Headset name")
                TextField(reference, { reference = it }, modifier = Modifier.width(280.dp),
                    leadingContent = { Icon(headset, null, Modifier.size(20.dp)) })
            }
            Column {
                Text("Driver diameter")
                TextField(diameter, { diameter = it }, modifier = Modifier.width(280.dp), trailingContent = { Text("mm") })
            }
        }
    }
}

@Composable
fun DeviceNameForm() {
    var name by remember { mutableStateOf("") }
    var checked by remember { mutableStateOf(false) }
    var passed by remember { mutableStateOf(false) }
    val focus = remember { FocusRequester() }
    val trimmed = name.trim()
    val message = when {
        !checked -> ""
        trimmed.isEmpty() -> "Enter a device name."
        trimmed.codePointCount(0, trimmed.length) > 20 -> "Device name cannot exceed 20 characters."
        else -> ""
    }
    fun checkName() {
        checked = true
        passed = trimmed.isNotEmpty() && trimmed.codePointCount(0, trimmed.length) <= 20
        if (!passed) focus.requestFocus()
    }
    Column(
        Modifier.widthIn(max = 340.dp).fillMaxWidth().background(Color(0xFF193449), RoundedCornerShape(16.dp)).padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp),
    ) {
        Text("Device name (required)", color = Color(0xFFF1F6FA))
        // design-node: device-name
        TextField(
            modifier = Modifier.fillMaxWidth().focusRequester(focus).semantics { contentDescription = "Device name (required)" },
            keyboardOptions = KeyboardOptions(imeAction = ImeAction.Done),
            keyboardActions = KeyboardActions(onDone = { checkName() }),
            value = name, onValueChange = { name = it; passed = false },
            placeholder = { Text("e.g. Living room headset") },
            supportingText = { Text(message.ifEmpty { "Required, up to 20 characters." }, color = if (message.isEmpty()) Color(0xFFCEDFEB) else Color(0xFFFFB5A6)) },
            isError = message.isNotEmpty(),
            colors = TextFieldDefaults.textFieldColors(
                backgroundColor = Color(0xFFCFDFEB), focusedColor = Color(0xFFF0F7FC), textColor = Color(0xFF192F42),
                placeholderColor = Color(0xFF41596C), errorColor = Color(0xFFA13A2B),
            ),
        )
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.End) {
            Button(onClick = { checkName() }, colors = ButtonDefaults.buttonColors(containerColor = Color(0xFFBFDDEF), contentColor = Color(0xFF173246))) { Text("Check name") }
        }
        if (passed) Text("Validation passed. The device name meets the rules.", color = Color(0xFFD7E9F8))
    }
}
