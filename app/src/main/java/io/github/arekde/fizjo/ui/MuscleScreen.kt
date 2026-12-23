package io.github.arekde.fizjo.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.gestures.rememberTransformableState
import androidx.compose.foundation.gestures.transformable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.pager.HorizontalPager
import androidx.compose.foundation.pager.rememberPagerState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.FilterChip
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import io.github.arekde.fizjo.R
import io.github.arekde.fizjo.data.Content
import io.github.arekde.fizjo.data.Illustration
import io.github.arekde.fizjo.data.Muscle
import kotlinx.coroutines.launch

@Composable
fun MuscleScreen(content: Content, m: Muscle, onBack: () -> Unit) {
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState())) {
        IconButton(onBack, Modifier.padding(start = 8.dp, top = 8.dp)) { AppIcon(R.drawable.ic_back, "Wróć") }
        Column(Modifier.padding(horizontal = 20.dp)) {
            ScreenTitle(m.pl)
            Text(m.lat, style = LatinStyle, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        Spacer(Modifier.height(16.dp))
        Gallery(m, content.illustrations(m.id))
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            val colors = LocalAnatomy.current
            Panel {
                Section("Przyczep początkowy", m.origin, colors.origin)
                Spacer(Modifier.height(16.dp))
                Section("Przyczep końcowy", m.insertion, colors.insertion)
            }
            Panel {
                Section("Unerwienie", listOf(m.nerveText))
                Text("Segmenty: ${m.roots}", color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodyMedium)
                Spacer(Modifier.height(16.dp))
                Section("Działanie", content.functionTexts(m))
            }
            if (m.notes.isNotBlank()) Panel { Section("Warto wiedzieć", listOf(m.notes)) }
        }
    }
}

@Composable
private fun Section(title: String, lines: List<String>, marker: Color? = null) {
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        if (marker != null) Box(Modifier.size(10.dp).background(marker, CircleShape))
        Text(title, style = MaterialTheme.typography.titleSmall, color = marker ?: MaterialTheme.colorScheme.primary)
    }
    Spacer(Modifier.height(4.dp))
    Bullets(lines)
}

@Composable
fun Bullets(lines: List<String>) {
    if (lines.size == 1) Text(lines[0].replaceFirstChar { it.uppercase() }, style = MaterialTheme.typography.bodyLarge)
    else lines.forEach { Row { Text("•  "); Text(it, style = MaterialTheme.typography.bodyLarge) } }
}

@Composable
private fun Gallery(m: Muscle, images: List<Illustration>) {
    if (images.isEmpty()) return
    val pager = rememberPagerState { images.size }
    val scope = rememberCoroutineScope()
    var zoomed by remember { mutableStateOf<Illustration?>(null) }

    Box(Modifier.padding(horizontal = 16.dp).clip(RoundedCornerShape(20.dp)).background(LocalAnatomy.current.plate)) {
        HorizontalPager(pager) { i ->
            AssetImage(
                images[i].file, "${m.pl}, ${images[i].label.lowercase()}. Stuknij, aby powiększyć.",
                Modifier.fillMaxWidth().aspectRatio(0.8f).clickable { zoomed = images[i] },
            )
        }
    }
    Row(
        Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()).padding(horizontal = 16.dp, vertical = 8.dp),
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        images.forEachIndexed { i, img ->
            FilterChip(pager.currentPage == i, { scope.launch { pager.animateScrollToPage(i) } }, { Text(img.label) })
        }
    }
    val attachments = images.filter { it.isAttachments }
    val note = listOf(
        m.imageNote,
        when {
            attachments.isEmpty() -> "Model 3D nie ma zaznaczonych przyczepów tego mięśnia. Pełna lista jest w opisie poniżej."
            attachments.none { it.showsInsertion } -> "Model 3D nie zaznacza przyczepu końcowego. Pełna lista jest w opisie poniżej."
            attachments.none { it.showsOrigin } -> "Model 3D nie zaznacza przyczepu początkowego. Pełna lista jest w opisie poniżej."
            else -> "Zaznaczone pola bywają niepełne. Pełna lista przyczepów jest w opisie poniżej."
        },
    ).filter { it.isNotBlank() }.joinToString(" ")
    Text(
        note, Modifier.padding(horizontal = 20.dp), style = MaterialTheme.typography.bodySmall,
        color = MaterialTheme.colorScheme.onSurfaceVariant,
    )
    zoomed?.let { ZoomDialog(it, m.pl) { zoomed = null } }
}

@Composable
private fun ZoomDialog(image: Illustration, name: String, onClose: () -> Unit) {
    Dialog(onClose, DialogProperties(usePlatformDefaultWidth = false, decorFitsSystemWindows = false)) {
        var scale by remember { mutableFloatStateOf(1f) }
        var offset by remember { mutableStateOf(Offset.Zero) }
        val state = rememberTransformableState { zoom, pan, _ ->
            scale = (scale * zoom).coerceIn(1f, 5f)
            offset = if (scale == 1f) Offset.Zero else offset + pan
        }
        Box(Modifier.fillMaxSize().background(LocalAnatomy.current.plate)) {
            AssetImage(
                image.file, "$name, ${image.label.lowercase()}",
                Modifier.fillMaxSize()
                    .pointerInput(Unit) {
                        detectTapGestures(onDoubleTap = {
                            scale = if (scale > 1f) 1f else 2.5f
                            offset = Offset.Zero
                        })
                    }
                    .transformable(state)
                    .graphicsLayer {
                        // Rysunku nie da się wypchnąć poza ekran.
                        val x = size.width * (scale - 1) / 2
                        val y = size.height * (scale - 1) / 2
                        offset = Offset(offset.x.coerceIn(-x, x), offset.y.coerceIn(-y, y))
                        scaleX = scale; scaleY = scale
                        translationX = offset.x; translationY = offset.y
                    },
            )
            IconButton(onClose, Modifier.align(Alignment.TopEnd).safeDrawingPadding().padding(8.dp)) {
                AppIcon(R.drawable.ic_close, "Zamknij")
            }
        }
    }
}
