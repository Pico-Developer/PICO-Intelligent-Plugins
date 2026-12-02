package com.example.appreference.toolbar

import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.size
import androidx.compose.ui.Modifier
import com.pico.spatial.ui.design.ToggleIconButton
import com.pico.spatial.ui.design.ToggleIconButtonDefaults
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.Icon
import com.pico.spatial.ui.design.IconButton
import com.pico.spatial.ui.design.IconButtonDefaults
import com.pico.spatial.ui.design.PicoTheme
import com.pico.spatial.ui.design.windows.Toolbar
import com.pico.spatial.ui.design.windows.ToolbarDefaults

// Omit muted for one segment.
@Composable
fun PlaybackTools(
    painter: @Composable (String) -> Painter,
    playing: Boolean,
    onPlayingChange: (Boolean) -> Unit,
    onPrevious: () -> Unit,
    onNext: () -> Unit,
    muted: Boolean? = null,
    onMutedChange: (Boolean) -> Unit = {},
) {
    val foreground = PicoTheme.colorScheme.labelPrimary
    val commandColors = IconButtonDefaults.iconButtonColors(
        containerColor = Color.Transparent, contentColor = foreground,
    )
    val supporting: (@Composable RowScope.() -> Unit)? = if (muted == null) null else ({
        PlaybackToggle(muted, onMutedChange, painter(if (muted) "ic_volume_slash" else "ic_volume_loud"),
            if (muted) "Unmute" else "Mute", foreground)
    })
    Toolbar(
        contentConfiguration = ToolbarDefaults.contentConfiguration(),
        supportingConfiguration = ToolbarDefaults.supportingConfiguration(),
        supportingContent = supporting,
    ) {
        IconButton(onClick = onPrevious, size = IconButtonDefaults.Regular, colors = commandColors) {
            Icon(painter("ic_player_previous"), "Previous", Modifier.size(20.dp))
        }
        PlaybackToggle(playing, onPlayingChange, painter(if (playing) "ic_player_pause" else "ic_player_play"),
            if (playing) "Pause" else "Play", foreground)
        IconButton(onClick = onNext, size = IconButtonDefaults.Regular, colors = commandColors) {
            Icon(painter("ic_player_next"), "Next", Modifier.size(20.dp))
        }
    }
}

@Composable
private fun PlaybackToggle(
    checked: Boolean, onChange: (Boolean) -> Unit, icon: Painter, label: String, foreground: Color,
) {
    ToggleIconButton(checked = checked, onCheckedChange = onChange, size = ToggleIconButtonDefaults.Regular,
        colors = ToggleIconButtonDefaults.toggleIconButtonColors(
            checkedContainerColor = Color.Transparent, uncheckedContainerColor = Color.Transparent,
            checkedContentColor = foreground, uncheckedContentColor = foreground,
        )) { Icon(icon, label, Modifier.size(20.dp)) }
}

// The owner supplies the main controls and removes this Toolbar after leaving the meeting.
@Composable
fun MeetingTools(
    endCallIcon: Painter,
    onEndSession: () -> Unit,
    controls: @Composable RowScope.() -> Unit,
) {
    Toolbar(
        contentConfiguration = ToolbarDefaults.contentConfiguration(),
        supportingConfiguration = ToolbarDefaults.supportingConfiguration(
            backgroundColor = PicoTheme.colorScheme.error,
        ),
        supportingContent = {
            IconButton(
                onClick = onEndSession,
                size = IconButtonDefaults.Regular,
                colors = IconButtonDefaults.iconButtonColors(
                    containerColor = Color.Transparent,
                    contentColor = PicoTheme.colorScheme.labelPrimaryLight,
                ),
            ) { Icon(endCallIcon, contentDescription = "End session") }
        },
        content = controls,
    )
}

@Composable
fun MusicTools(
    painter: @Composable (String) -> Painter,
    playing: Boolean,
    repeat: Boolean,
    queueOpen: Boolean,
    favorite: Boolean,
    onPrevious: () -> Unit,
    onPlayPause: () -> Unit,
    onNext: () -> Unit,
    onRepeatChange: (Boolean) -> Unit,
    onQueueChange: (Boolean) -> Unit,
    onFavoriteChange: (Boolean) -> Unit,
) {
    val apricot = Color(0xFFF3D2A5)
    val ink = Color(0xFF492F23)
    val commandColors = IconButtonDefaults.iconButtonColors(
        containerColor = Color.Transparent, contentColor = ink,
    )
    val optionColors = ToggleIconButtonDefaults.toggleIconButtonColors(
        uncheckedContainerColor = Color.Transparent, uncheckedContentColor = Color.White,
        checkedContainerColor = apricot, checkedContentColor = ink,
    )
    Toolbar(
        contentConfiguration = ToolbarDefaults.contentConfiguration(backgroundColor = apricot),
        supportingConfiguration = ToolbarDefaults.supportingConfiguration(backgroundColor = Color(0xFF59382B)),
        supportingContent = {
            ToggleIconButton(checked = repeat, onCheckedChange = onRepeatChange, colors = optionColors, size = ToggleIconButtonDefaults.Regular) {
                Icon(painter("ic_repeat"), "Repeat", Modifier.size(20.dp))
            }
            ToggleIconButton(checked = queueOpen, onCheckedChange = onQueueChange, colors = optionColors, size = ToggleIconButtonDefaults.Regular) {
                Icon(painter("ic_player_music"), "Playback queue", Modifier.size(20.dp))
            }
            ToggleIconButton(checked = favorite, onCheckedChange = onFavoriteChange, colors = optionColors, size = ToggleIconButtonDefaults.Regular) {
                Icon(painter(if (favorite) "ic_heart_fill" else "ic_heart"), "Favorite current track", Modifier.size(20.dp))
            }
        },
    ) {
        IconButton(onClick = onPrevious, colors = commandColors, size = IconButtonDefaults.Regular) {
            Icon(painter("ic_player_previous"), "Previous track", Modifier.size(20.dp))
        }
        IconButton(onClick = onPlayPause, colors = commandColors, size = IconButtonDefaults.Regular) {
            Icon(painter(if (playing) "ic_player_pause" else "ic_player_play"), if (playing) "Pause" else "Play", Modifier.size(20.dp))
        }
        IconButton(onClick = onNext, colors = commandColors, size = IconButtonDefaults.Regular) {
            Icon(painter("ic_player_next"), "Next track", Modifier.size(20.dp))
        }
    }
}
