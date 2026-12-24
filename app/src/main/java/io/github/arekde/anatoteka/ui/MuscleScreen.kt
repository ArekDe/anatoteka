package io.github.arekde.anatoteka.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.gestures.rememberTransformableState
import androidx.compose.foundation.gestures.transformable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.FlowRow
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
import androidx.compose.material3.AssistChip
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
import androidx.compose.ui.platform.LocalInspectionMode
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import io.github.arekde.anatoteka.R
import io.github.arekde.anatoteka.data.Attachment
import io.github.arekde.anatoteka.data.Content
import io.github.arekde.anatoteka.data.Illustration
import io.github.arekde.anatoteka.data.Muscle
import io.github.arekde.anatoteka.three.Variant
import kotlinx.coroutines.launch

@Composable
fun MuscleScreen(content: Content, m: Muscle, variant: Variant, onVariant: (Variant) -> Unit, onPage: (String) -> Unit, onBack: () -> Unit) {
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState())) {
        IconButton(onBack, Modifier.padding(start = 8.dp, top = 8.dp)) { AppIcon(R.drawable.ic_back, stringResource(R.string.back)) }
        Column(Modifier.padding(horizontal = 20.dp)) {
            ScreenTitle(m.name)
            Text(m.lat, style = LatinStyle, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        Spacer(Modifier.height(16.dp))
        Gallery(content, m, variant, onVariant) { onPage("model/${Topic.muscle(m.id)}") }
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            val colors = LocalAnatomy.current
            Panel {
                Section(stringResource(R.string.origin), m.origin.map(Attachment::toString), colors.origin)
                Spacer(Modifier.height(16.dp))
                Section(stringResource(R.string.insertion), m.insertion.map(Attachment::toString), colors.insertion)
            }
            Panel {
                val nerves = m.nerves.mapNotNull(content::nerve)
                // Opis, który tylko powtarza nazwę z przycisku, jest zbędny.
                Section(stringResource(R.string.innervation), listOf(m.nerveText).filterNot { it.equals(nerves.singleOrNull()?.name, ignoreCase = true) })
                FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    nerves.forEach { n -> AssistChip({ onPage(Topic.nerve(n.id)) }, { Text(n.name) }) }
                }
                Text(stringResource(R.string.segments, m.roots), color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodyMedium)
                Spacer(Modifier.height(12.dp))
                Section(stringResource(R.string.action), content.functionTexts(m))
            }
            if (m.notes.isNotBlank()) Panel { Section(stringResource(R.string.good_to_know), listOf(m.notes)) }
        }
    }
}

@Composable
fun Section(title: String, lines: List<String>, marker: Color? = null) {
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        if (marker != null) Box(Modifier.size(10.dp).background(marker, CircleShape))
        Text(title, style = MaterialTheme.typography.titleSmall, color = marker ?: MaterialTheme.colorScheme.primary)
    }
    Spacer(Modifier.height(4.dp))
    Bullets(lines)
}

@Composable
fun Bullets(lines: List<String>, style: TextStyle = MaterialTheme.typography.bodyLarge) {
    if (lines.isEmpty()) return
    if (lines.size == 1) Text(lines[0].replaceFirstChar { it.uppercase() }, style = style)
    else lines.forEach { Row { Text("•  ", style = style); Text(it, style = style) } }
}

@Composable
private fun Gallery(content: Content, m: Muscle, variant: Variant, onVariant: (Variant) -> Unit, onOpen3D: () -> Unit) {
    val topic = Topic.of(content, Topic.muscle(m.id))!!
    val images = content.illustrations(m.id, topic.variant(variant).sex).ifEmpty { return }
    // Strona 0 to obracany model, dalej gotowe rysunki.
    val pager = rememberPagerState { images.size + 1 }
    val scope = rememberCoroutineScope()
    var zoomed by remember { mutableStateOf<Illustration?>(null) }
    val viewer = remember(m.id) { Viewer3DState(topic.focus, topic.view) }

    Box(Modifier.padding(horizontal = 16.dp).clip(RoundedCornerShape(20.dp)).background(LocalAnatomy.current.plate)) {
        HorizontalPager(pager) { i ->
            val frame = Modifier.fillMaxWidth().aspectRatio(0.8f)
            if (i == 0) Box(frame) {
                // Zanim model się wczyta (albo gdy telefon go nie udźwignie), widać zwykły rysunek.
                if (viewer.model == null || viewer.failed || LocalInspectionMode.current) AssetImage(images.first().file, m.name, Modifier.fillMaxSize())
                if (!viewer.failed) InlineViewer3D(viewer, topic.variant(variant), onVariant.takeIf { topic.only == null }, m.name, onOpen3D, Modifier.fillMaxSize())
            } else {
                val image = images[i - 1]
                AssetImage(image.file, stringResource(R.string.tap_to_enlarge, m.name, stringResource(image.label)), frame.clickable { zoomed = image })
            }
        }
    }
    Row(
        Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()).padding(horizontal = 16.dp, vertical = 8.dp),
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        (listOf("3D") + images.map { stringResource(it.label) }).forEachIndexed { i, label ->
            FilterChip(pager.currentPage == i, { scope.launch { pager.animateScrollToPage(i) } }, { Text(label) })
        }
    }
    val note = listOfNotNull(m.imageNote, content.missingAttachments(m)?.let { stringResource(it) }).filter { it.isNotBlank() }.joinToString(" ")
    if (note.isNotBlank()) Text(
        note, Modifier.padding(horizontal = 20.dp), style = MaterialTheme.typography.bodySmall,
        color = MaterialTheme.colorScheme.onSurfaceVariant,
    )
    zoomed?.let { ZoomDialog(it, m.name) { zoomed = null } }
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
                image.file, "$name, ${stringResource(image.label)}",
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
                AppIcon(R.drawable.ic_close, stringResource(R.string.close))
            }
        }
    }
}
