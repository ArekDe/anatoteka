package io.github.arekde.anatoteka.ui

import androidx.annotation.StringRes
import androidx.compose.animation.core.animate
import androidx.compose.foundation.AndroidEmbeddedExternalSurface
import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.gestures.calculatePan
import androidx.compose.foundation.gestures.calculateZoom
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.IntrinsicSize
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AssistChip
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.FilledTonalButton
import androidx.compose.material3.FilterChip
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.SegmentedButton
import androidx.compose.material3.SegmentedButtonDefaults
import androidx.compose.material3.SingleChoiceSegmentedButtonRow
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.Stable
import androidx.compose.runtime.derivedStateOf
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.listSaver
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshotFlow
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.input.pointer.positionChange
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalInspectionMode
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.unit.dp
import io.github.arekde.anatoteka.R
import io.github.arekde.anatoteka.data.Content
import io.github.arekde.anatoteka.three.Camera
import io.github.arekde.anatoteka.three.Egl
import io.github.arekde.anatoteka.three.Focus
import io.github.arekde.anatoteka.three.Layers
import io.github.arekde.anatoteka.three.Model3D
import io.github.arekde.anatoteka.three.Options
import io.github.arekde.anatoteka.three.PartKind
import io.github.arekde.anatoteka.three.Picked
import io.github.arekde.anatoteka.three.Quality
import io.github.arekde.anatoteka.three.Renderer
import io.github.arekde.anatoteka.three.Rgb
import io.github.arekde.anatoteka.three.Scene
import io.github.arekde.anatoteka.three.Sex
import io.github.arekde.anatoteka.three.Variant
import io.github.arekde.anatoteka.three.bounds
import io.github.arekde.anatoteka.three.boneTexture
import io.github.arekde.anatoteka.three.layers
import io.github.arekde.anatoteka.three.pick
import java.util.concurrent.Executors
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Job
import kotlinx.coroutines.asCoroutineDispatcher
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.conflate
import kotlinx.coroutines.flow.filterNotNull
import kotlinx.coroutines.flow.takeWhile
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

@Stable
class Viewer3DState(val focus: Focus, private val startView: String, start: Options = Options()) {
    var model by mutableStateOf<Model3D?>(null)
        private set
    /** Model, do którego odnosi się kamera: męski i żeński mają inne wymiary. */
    private var cameraFor: Sex? = null
    var failed by mutableStateOf(false)
    var camera by mutableStateOf<Camera?>(null)
    var options by mutableStateOf(start)
    var picked by mutableStateOf<Picked?>(null)
    var touched by mutableStateOf(false)
    var size by mutableStateOf(IntSize.Zero)

    /** Liczone tylko po zmianie przełączników, a nie przy każdym ruchu kamery. */
    val layers: Layers? by derivedStateOf { model?.let { layers(it, focus, options, picked) } }

    private val aspect get() = if (size.height == 0) 0.8f else size.width.toFloat() / size.height
    private fun framing(view: String) = model?.let { Camera.framing(it.bounds(focus), view, aspect) }

    fun reset() { camera = framing(startView) }

    fun show(next: Model3D, sex: Sex) {
        val old = model
        if (cameraFor != null && cameraFor != sex) camera = if (old == null) null else camera?.follow(old, next)
        cameraFor = sex
        model = next
    }
    val limits: ClosedFloatingPointRange<Float> get() {
        val base = framing(startView)?.distance ?: 1f
        return (base * 0.2f).coerceIn(0.06f, 0.4f)..maxOf(base * 1.2f, (base * 3f).coerceAtMost(4f))
    }

    suspend fun turnTo(view: String) {
        val from = camera ?: return
        val to = framing(view) ?: return
        animate(0f, 1f) { t, _ -> camera = Camera.lerp(from, to, t) }
    }

    fun pick(x: Float, y: Float, touchPx: Float) {
        picked = model?.pick(layers ?: return, camera ?: return, x, y, size.width, size.height, touchPx)
    }

    fun set(options: Options) { this.options = options; picked = null }

    /** Zdjęte części, które teraz byłoby widać, w kolejności zdejmowania. Przywrócenie innych nic by nie zmieniło. */
    val hidden: List<String> by derivedStateOf {
        val o = options
        val m = model ?: return@derivedStateOf o.hidden
        fun has(id: String, vararg kinds: PartKind) = kinds.any { m.parts(it, id).isNotEmpty() }
        o.hidden.filter { id ->
            (o.organs || focus is Focus.Organ) && has(id, PartKind.ORGAN) ||
                o.muscles && m.depth(id) >= o.depth && has(id, PartKind.MUSCLE, PartKind.BODY_MUSCLE, PartKind.BACKDROP) ||
                focus is Focus.Joint && id in focus.parts || o.joints && m.joints.any { it.id == id } || o.fasciae && m.fasciae.any { it.id == id }
        }
    }
    /** Części można zdejmować i zaglądać pod spód w widoku całego ciała, na stronie stawu i, jeśli do niego należą, na stronie narządu. */
    fun removable(p: Picked): Boolean = when (p.kind) {
        PartKind.MUSCLE, PartKind.BODY_MUSCLE, PartKind.BACKDROP, PartKind.JOINT, PartKind.FASCIA -> focus == Focus.Skeleton || focus is Focus.Joint
        PartKind.ORGAN -> focus == Focus.Skeleton || focus is Focus.Organ && p.id in focus.parts
        else -> false
    }
    fun hide(id: String) = set(options.copy(hidden = options.hidden + id))
    fun restoreLast() { hidden.lastOrNull()?.let { set(options.copy(hidden = options.hidden - it)) } }
    fun restoreAll() = set(options.copy(hidden = emptyList()))

    companion object {
        /** Widok przetrwa obrót telefonu i zajrzenie na stronę mięśnia. */
        fun saver(topic: Topic) = listSaver<Viewer3DState, Any>(
            save = { s ->
                val o = s.options
                listOf(o.attachments, o.muscles, o.nerves, o.xray, o.depth, ArrayList(o.hidden), o.vessels, o.organs, o.joints, o.fasciae, s.cameraFor?.name.orEmpty()) +
                    s.camera?.run { listOf(yaw, pitch, distance, x, y, z) }.orEmpty()
            },
            restore = { v ->
                val hidden = (v[5] as List<*>).filterIsInstance<String>()
                val c = v.drop(11).filterIsInstance<Float>()
                fun on(i: Int) = v[i] as Boolean
                Viewer3DState(topic.focus, topic.view, Options(on(0), on(1), on(2), on(3), v[4] as Int, hidden, on(6), on(7), on(8), on(9)))
                    .apply {
                        if (c.isNotEmpty()) camera = Camera(c[0], c[1], c[2], c[3], c[4], c[5])
                        cameraFor = Sex.entries.find { it.name == v[10] }
                    }
            },
        )
    }
}

private fun Color.toRgb() = Rgb(red, green, blue)

/** Sama powierzchnia 3D. Rysuje tylko wtedy, gdy coś się zmieni, więc w spoczynku nie zużywa baterii. */
@Composable
fun Viewer3D(state: Viewer3DState, variant: Variant, description: String, modifier: Modifier = Modifier) {
    val context = LocalContext.current.applicationContext
    val background = LocalAnatomy.current.plate.toRgb()
    LaunchedEffect(state, variant) {
        try {
            state.show(Model3D.load(context, variant), variant.sex)
        } catch (e: CancellationException) {
            throw e
        } catch (_: Throwable) { // także brak pamięci: zostają zwykłe rysunki
            state.failed = true
        }
    }
    LaunchedEffect(state, state.model, state.size) {
        if (state.camera == null && state.model != null && state.size != IntSize.Zero) state.reset()
    }
    Box(modifier.onSizeChanged { state.size = it }.semantics { contentDescription = description }) {
        val model = state.model
        if (model == null || LocalInspectionMode.current) return@Box
        val scene = remember(state, model) { MutableStateFlow<Scene?>(null) }
        LaunchedEffect(state, model, background) {
            snapshotFlow { state.camera?.let { c -> state.layers?.let { Scene(c, it, background) } } }
                .collect { scene.value = it }
        }
        key(model) {
            AndroidEmbeddedExternalSurface(Modifier.fillMaxSize(), isOpaque = true) {
                onSurface { surface, width, height ->
                    val size = MutableStateFlow(IntSize(width, height))
                    surface.onChanged { w, h -> size.value = IntSize(w, h) }
                    // Własny wątek na czas życia powierzchni: kontekst OpenGL należy do jednego wątku.
                    Executors.newSingleThreadExecutor().asCoroutineDispatcher().use { gl ->
                        withContext(gl) {
                            var egl: Egl? = null
                            try {
                                egl = Egl(surface)
                                val renderer = Renderer(model, boneTexture(context))
                                combine(scene.filterNotNull(), size, ::Pair).conflate().takeWhile { (s, wh) ->
                                    renderer.draw(s, wh.width, wh.height)
                                    egl.swap()
                                }.collect {}
                            } catch (e: CancellationException) {
                                throw e
                            } catch (_: RuntimeException) {
                                // Powierzchnia mogła też zniknąć w trakcie zamykania ekranu: to nie jest błąd telefonu.
                                if (surface.isValid) state.failed = true
                            } finally {
                                egl?.release()
                            }
                        }
                    }
                }
            }
        }
    }
}

/** Podgląd na stronie mięśnia: ruch w bok obraca, ruch w pionie dalej przewija stronę. */
@Composable
fun InlineViewer3D(state: Viewer3DState, variant: Variant, onVariant: ((Variant) -> Unit)?, name: String, onOpen: () -> Unit, modifier: Modifier = Modifier) {
    Box(
        modifier
            .pointerInput(state) {
                detectHorizontalDragGestures { change, dx ->
                    change.consume()
                    state.touched = true
                    state.camera = state.camera?.rotate(dx, 0f, density)
                }
            }
            .pointerInput(state) { detectTapGestures { onOpen() } },
    ) {
        Viewer3D(state, variant, stringResource(R.string.model_drag, name), Modifier.fillMaxSize())
        when {
            state.failed -> Hint(stringResource(R.string.no_3d), Modifier.align(Alignment.Center))
            !state.touched -> Hint(stringResource(R.string.drag_to_rotate), Modifier.align(Alignment.TopCenter))
        }
        if (onVariant != null && !state.failed) SexPicker(variant.sex, { onVariant(variant.copy(sex = it)) }, Modifier.align(Alignment.BottomStart).padding(12.dp))
        FilledTonalButton(onOpen, Modifier.align(Alignment.BottomEnd).padding(12.dp)) { Text(stringResource(R.string.full_screen)) }
    }
}

@Composable
private fun Hint(text: String, modifier: Modifier) {
    Surface(modifier.padding(12.dp), shape = CircleShape, color = MaterialTheme.colorScheme.surfaceContainerHigh.copy(alpha = 0.9f)) {
        Text(text, Modifier.padding(horizontal = 14.dp, vertical = 6.dp), style = MaterialTheme.typography.labelMedium)
    }
}

/** Podgląd w ramce na stronie kości, stawu, nerwu, naczynia i narządu. */
@Composable
fun ViewerCard(topic: Topic, variant: Variant, onVariant: (Variant) -> Unit, onOpen: () -> Unit) {
    val state = remember(topic.route) { Viewer3DState(topic.focus, topic.view, topic.options) }
    Box(Modifier.padding(horizontal = 16.dp).fillMaxWidth().aspectRatio(0.8f).clip(RoundedCornerShape(20.dp)).background(LocalAnatomy.current.plate)) {
        InlineViewer3D(state, topic.variant(variant), onVariant.takeIf { topic.only == null }, topic.title, onOpen, Modifier.fillMaxSize())
    }
}

@Composable
fun Model3DScreen(content: Content, topic: Topic, variant: Variant, onVariant: (Variant) -> Unit, onPage: (String) -> Unit, onBack: () -> Unit) {
    val state = rememberSaveable(topic.route, saver = Viewer3DState.saver(topic)) { Viewer3DState(topic.focus, topic.view, topic.options) }
    Model3DScreen(content, topic, state, variant, onVariant, onPage, onBack)
}

@Composable
internal fun Model3DScreen(
    content: Content, topic: Topic, state: Viewer3DState, variant: Variant,
    onVariant: (Variant) -> Unit, onPage: (String) -> Unit, onBack: () -> Unit,
) {
    val scope = rememberCoroutineScope()
    var turning by remember { mutableStateOf<Job?>(null) }
    var gestures by rememberSaveable { mutableIntStateOf(0) }

    Column(Modifier.fillMaxSize().background(LocalAnatomy.current.plate)) {
        Row(Modifier.fillMaxWidth().padding(start = 8.dp, top = 8.dp, end = 16.dp, bottom = 8.dp), verticalAlignment = Alignment.CenterVertically) {
            IconButton(onBack) { AppIcon(R.drawable.ic_back, stringResource(R.string.back)) }
            Column(Modifier.weight(1f).padding(start = 4.dp)) {
                Text(topic.title, style = MaterialTheme.typography.titleMedium)
                Text(topic.latin, style = LatinStyle, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            if (topic.only == null) SexPicker(variant.sex, { onVariant(variant.copy(sex = it)) }, Modifier.padding(start = 12.dp))
        }
        Box(Modifier.weight(1f).fillMaxWidth()) {
            Box(
                Modifier.fillMaxSize()
                    .pointerInput(state) {
                        awaitEachGesture {
                            awaitFirstDown(requireUnconsumed = false)
                            turning?.cancel()
                            var moved = Offset.Zero
                            var moving = false
                            do {
                                val event = awaitPointerEvent()
                                val fingers = event.changes.count { it.pressed }
                                val d = event.changes.first().positionChange()
                                moved += d
                                if (!moving && (fingers >= 2 || moved.getDistance() > viewConfiguration.touchSlop)) {
                                    moving = true
                                    gestures++
                                }
                                val c = state.camera
                                if (moving && c != null) {
                                    state.camera = if (fingers >= 2) {
                                        val pan = event.calculatePan()
                                        c.zoom(event.calculateZoom(), state.limits).pan(pan.x, pan.y, size.height)
                                    } else c.rotate(d.x, d.y, density)
                                    // Zużyty ruch nie zostanie na końcu uznany za stuknięcie.
                                    event.changes.forEach { it.consume() }
                                }
                            } while (event.changes.any { it.pressed })
                        }
                    }
                    .pointerInput(state) {
                        detectTapGestures(
                            onDoubleTap = { state.picked = null; state.reset() },
                            onTap = { state.pick(it.x, it.y, 14.dp.toPx()) },
                        )
                    },
            ) { Viewer3D(state, topic.variant(variant), stringResource(R.string.model_name, topic.title), Modifier.fillMaxSize()) }
            when {
                state.failed -> Hint(stringResource(R.string.no_3d), Modifier.align(Alignment.Center))
                state.model == null -> Hint(stringResource(R.string.loading_model), Modifier.align(Alignment.Center))
                gestures < 2 -> Hint(stringResource(R.string.gestures), Modifier.align(Alignment.TopCenter))
            }
            Column(Modifier.align(Alignment.BottomCenter).padding(4.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                state.picked?.let { p ->
                    PickedCard(content, p, topic.route, { state.hide(p.id) }.takeIf { state.removable(p) }, onPage)
                }
                if (state.hidden.isNotEmpty()) HiddenBar(state)
            }
        }
        Controls(topic, state, variant.quality, { onVariant(variant.copy(quality = it)) }) { view ->
            turning?.cancel()
            turning = scope.launch { state.turnTo(view) }
        }
    }
}

/** Nazwa wskazanej części, łacina i adres jej strony, jeśli ją ma. */
private fun Content.describe(p: Picked, current: String): Triple<String, String, String?>? = when (p.kind) {
    PartKind.MUSCLE, PartKind.BODY_MUSCLE -> muscle(p.id.removeSuffix(Model3D.LEFT))?.let { Triple(it.name, it.lat, Topic.muscle(it.id)) }
    PartKind.NERVE -> nerve(p.id.removeSuffix(Model3D.LEFT))?.let { Triple(it.name, it.lat, Topic.nerve(it.id)) }
    PartKind.BONE -> bonePart(p.id)?.let { (page, part) -> Triple(part.name, part.lat, Topic.bone(page.id)) }
    PartKind.ARTERY, PartKind.VEIN -> vesselPart(p.id)?.let { (page, part) -> Triple(part.name, part.lat, Topic.vessel(page.id)) }
    PartKind.ORGAN -> organPart(p.id)?.let { (page, part) -> Triple(part.name, part.lat, Topic.organ(page.id)) }
    PartKind.JOINT, PartKind.FASCIA -> jointPart(p.id)?.let { (page, part) ->
        val route = Topic.joint(page.id)
        // Torebkę stawową ma wiele stawów, więc poza stroną stawu trzeba powiedzieć, który to.
        Triple(if (isSharedName(part) && route != current) "${page.name}: ${part.name}" else part.name, part.lat, route)
    }
    PartKind.BACKDROP -> band(p.id.removeSuffix(Model3D.LEFT))?.let {
        Triple(it.name, it.lat, jointPart(it.id)?.let { (page) -> Topic.joint(page.id) } ?: organPart(it.id)?.let { (page) -> Topic.organ(page.id) })
    }
    PartKind.ORIGIN, PartKind.INSERTION -> null
}

@Composable
private fun PickedCard(content: Content, picked: Picked, current: String, onHide: (() -> Unit)?, onPage: (String) -> Unit) {
    val (name, latin, page) = content.describe(picked, current) ?: return
    Surface(Modifier.padding(8.dp), shape = RoundedCornerShape(16.dp), color = MaterialTheme.colorScheme.surfaceContainerHigh) {
        // Przy długiej nazwie albo dużych literach przyciski schodzą do nowej linii.
        FlowRow(Modifier.padding(start = 16.dp, end = 8.dp, top = 8.dp, bottom = 8.dp), itemVerticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.padding(end = 12.dp)) {
                Text(if (picked.id.endsWith(Model3D.LEFT)) stringResource(R.string.left_side, name) else name, style = MaterialTheme.typography.titleSmall)
                Text(latin, style = LatinStyle, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            Row {
                if (onHide != null) TextButton(onHide) { Text(stringResource(R.string.hide)) }
                if (page != null && page != current) FilledTonalButton({ onPage(page) }) { Text(stringResource(R.string.show)) }
            }
        }
    }
}

/** Przywracanie zdjętych części. Leży na modelu, bo zmiana wysokości panelu przesuwałaby go pod palcem. */
@Composable
private fun HiddenBar(state: Viewer3DState) {
    FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp, Alignment.CenterHorizontally)) {
        FilledTonalButton(state::restoreLast, contentPadding = ButtonDefaults.ButtonWithIconContentPadding) {
            AppIcon(R.drawable.ic_undo, null, Modifier.size(ButtonDefaults.IconSize))
            Spacer(Modifier.width(ButtonDefaults.IconSpacing))
            Text(stringResource(R.string.undo))
        }
        if (state.hidden.size > 1) FilledTonalButton(state::restoreAll) { Text(stringResource(R.string.restore_all, state.hidden.size)) }
    }
}

/** Przełącznik jednej warstwy widoku. */
private class Switch(@param:StringRes val label: Int, val on: (Options) -> Boolean, val flip: (Options) -> Options)

private fun switches(focus: Focus, attachments: Boolean): List<Switch> = buildList {
    fun add(label: Int?, on: (Options) -> Boolean, flip: (Options) -> Options) { if (label != null) add(Switch(label, on, flip)) }
    add(R.string.attachments.takeIf { attachments }, Options::attachments) { it.copy(attachments = !it.attachments) }
    val nerves = when (focus) {
        is Focus.Muscle -> if (focus.nerves.size > 1) R.string.nerves else R.string.nerve
        is Focus.Nerve -> R.string.other_nerves
        Focus.Skeleton -> R.string.nerves
        else -> null
    }
    add(nerves, Options::nerves) { it.copy(nerves = !it.nerves) }
    val muscles = when (focus) {
        is Focus.Muscle -> R.string.nearby_muscles
        is Focus.Nerve -> if (focus.muscles.isEmpty()) null else R.string.supplied_muscles
        is Focus.Joint -> if (focus.muscles.isEmpty()) R.string.nearby_muscles else R.string.muscles
        Focus.Skeleton -> R.string.muscles
        else -> null
    }
    add(muscles, Options::muscles) { it.copy(muscles = !it.muscles) }
    val joints = when (focus) {
        is Focus.Joint -> if (focus.fascia) null else R.string.nearby_joints
        Focus.Skeleton -> R.string.joints
        else -> null
    }
    add(joints, Options::joints) { it.copy(joints = !it.joints) }
    val fasciae = when (focus) {
        is Focus.Joint -> if (focus.fascia) R.string.nearby_fasciae else null
        Focus.Skeleton -> R.string.fasciae
        else -> null
    }
    add(fasciae, Options::fasciae) { it.copy(fasciae = !it.fasciae) }
    val vessels = when (focus) {
        is Focus.Vessel -> R.string.other_vessels
        is Focus.Organ -> R.string.nearby_vessels
        Focus.Skeleton -> R.string.vessels
        else -> null
    }
    add(vessels, Options::vessels) { it.copy(vessels = !it.vessels) }
    val organs = when (focus) {
        is Focus.Vessel -> if (focus.organs.isEmpty()) null else R.string.organs
        is Focus.Organ -> R.string.nearby_organs
        Focus.Skeleton -> R.string.organs
        else -> null
    }
    add(organs, Options::organs) { it.copy(organs = !it.organs) }
    add(R.string.see_through_bones.takeIf { focus !is Focus.Muscle }, Options::xray) { it.copy(xray = !it.xray) }
}

@Composable
private fun Controls(topic: Topic, state: Viewer3DState, quality: Quality, onQuality: (Quality) -> Unit, onView: (String) -> Unit) {
    val focus = state.focus
    val o = state.options
    fun set(options: Options) = state.set(options)
    Surface(color = MaterialTheme.colorScheme.background) {
        Column(Modifier.fillMaxWidth().padding(vertical = 8.dp)) {
            val scrolling = Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()).padding(horizontal = 16.dp)
            Row(scrolling, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                for ((view, label) in listOf("przod" to R.string.view_front, "bok" to R.string.view_side, "tyl" to R.string.view_back, "przysrodek" to if (focus.bothSides) R.string.view_left else R.string.view_medial)) {
                    AssistChip({ onView(view) }, { Text(stringResource(label)) })
                }
            }
            Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()).padding(horizontal = 16.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                val attachments = focus is Focus.Muscle && state.model?.hasAttachments(focus.id) != false
                // Najpierw to, od czego widok się zaczyna, bo reszta może się nie zmieścić na ekranie.
                for (s in switches(focus, attachments).sortedByDescending { it.on(topic.options) }) {
                    FilterChip(s.on(o), { set(s.flip(o)) }, { Text(stringResource(s.label)) })
                }
            }
            if (focus == Focus.Skeleton && o.muscles) SingleChoiceSegmentedButtonRow(Modifier.fillMaxWidth().padding(horizontal = 16.dp).height(IntrinsicSize.Min)) {
                listOf(R.string.all, R.string.depth_deeper, R.string.depth_deepest).forEachIndexed { i, label ->
                    SegmentedButton(o.depth == i + 1, { set(o.copy(depth = i + 1)) }, SegmentedButtonDefaults.itemShape(i, Model3D.DEPTHS), Modifier.fillMaxHeight(), icon = {}) { Text(stringResource(label)) }
                }
            }
            if (focus is Focus.Muscle && o.attachments) Legend(state.model, focus.id)
            // Tekst nie zależy od wskazanej części, bo zmiana wysokości panelu przesuwałaby model pod palcem.
            val note = when {
                o.attachments -> null
                o.muscles || o.nerves || focus !is Focus.Muscle -> stringResource(R.string.tap_part)
                else -> topic.note.takeIf { it.isNotBlank() }
            }
            if (note != null) Text(note, Modifier.padding(horizontal = 20.dp, vertical = 4.dp), style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            // Gdy napis i przełącznik nie mieszczą się obok siebie, przełącznik schodzi do nowej linii.
            FlowRow(Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 4.dp), Arrangement.SpaceBetween, itemVerticalAlignment = Alignment.CenterVertically) {
                Text(stringResource(R.string.quality), Modifier.padding(end = 8.dp), style = MaterialTheme.typography.labelLarge)
                QualityPicker(quality, onQuality, Modifier.widthIn(min = 240.dp))
            }
        }
    }
}

/** Model męski albo żeński. Na modelu są same znaki, a w ustawieniach także nazwy. */
@Composable
fun SexPicker(sex: Sex, onSex: (Sex) -> Unit, modifier: Modifier = Modifier, named: Boolean = false) {
    SingleChoiceSegmentedButtonRow(modifier.height(IntrinsicSize.Min)) {
        Sex.entries.forEachIndexed { i, s ->
            val name = stringResource(s.label)
            SegmentedButton(
                sex == s, { onSex(s) }, SegmentedButtonDefaults.itemShape(i, Sex.entries.size), Modifier.fillMaxHeight(),
                // Na stronie mięśnia przełącznik leży na modelu, więc nie może być przezroczysty.
                colors = SegmentedButtonDefaults.colors(inactiveContainerColor = MaterialTheme.colorScheme.surface),
                icon = { if (named) AppIcon(s.icon, null, Modifier.size(SegmentedButtonDefaults.IconSize)) },
            ) { if (named) Text(name) else AppIcon(s.icon, name) }
        }
    }
}

@Composable
fun QualityPicker(quality: Quality, onQuality: (Quality) -> Unit, modifier: Modifier = Modifier) {
    SingleChoiceSegmentedButtonRow(modifier.height(IntrinsicSize.Min)) {
        Quality.entries.forEachIndexed { i, q ->
            SegmentedButton(quality == q, { onQuality(q) }, SegmentedButtonDefaults.itemShape(i, Quality.entries.size), Modifier.fillMaxHeight()) { Text(stringResource(q.label)) }
        }
    }
}

@Composable
private fun Legend(model: Model3D?, id: String) {
    val a = LocalAnatomy.current
    Row(Modifier.padding(horizontal = 20.dp, vertical = 4.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        for ((kind, color, label) in listOf(Triple(PartKind.ORIGIN, a.origin, R.string.legend_origin), Triple(PartKind.INSERTION, a.insertion, R.string.legend_insertion))) {
            val present = model?.parts(kind, id)?.isNotEmpty() != false
            Box(Modifier.size(10.dp).background(if (present) color else MaterialTheme.colorScheme.outlineVariant, CircleShape))
            Text(stringResource(label).let { if (present) it else stringResource(R.string.legend_absent, it) }, style = MaterialTheme.typography.bodySmall)
            Spacer(Modifier.width(8.dp))
        }
    }
}
