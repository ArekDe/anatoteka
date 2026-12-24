package io.github.arekde.anatoteka.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AssistChip
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import io.github.arekde.anatoteka.R
import io.github.arekde.anatoteka.data.Bone
import io.github.arekde.anatoteka.data.Content
import io.github.arekde.anatoteka.data.Joint
import io.github.arekde.anatoteka.data.Movement
import io.github.arekde.anatoteka.data.Nerve
import io.github.arekde.anatoteka.data.Organ
import io.github.arekde.anatoteka.data.Vessel
import io.github.arekde.anatoteka.three.Variant

/** Wspólny układ strony: nazwa, podgląd 3D i opis. */
@Composable
private fun Page(topic: Topic, variant: Variant, onVariant: (Variant) -> Unit, onPage: (String) -> Unit, onBack: () -> Unit, body: @Composable () -> Unit) {
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState())) {
        IconButton(onBack, Modifier.padding(start = 8.dp, top = 8.dp)) { AppIcon(R.drawable.ic_back, stringResource(R.string.back)) }
        Column(Modifier.padding(horizontal = 20.dp)) {
            ScreenTitle(topic.title)
            Text(topic.latin, style = LatinStyle, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        Spacer(Modifier.height(16.dp))
        ViewerCard(topic, variant, onVariant) { onPage("model/${topic.route}") }
        if (topic.note.isNotBlank()) Text(
            topic.note, Modifier.padding(start = 20.dp, end = 20.dp, top = 8.dp),
            style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) { body() }
    }
}

/** Przyciski prowadzące do innych stron: adres i nazwa. */
@Composable
private fun Links(pages: List<Pair<String, String>>, onPage: (String) -> Unit) {
    FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        pages.forEach { (route, name) -> AssistChip({ onPage(route) }, { Text(name) }) }
    }
}

@Composable
private fun MuscleLinks(content: Content, title: String, ids: List<String>, marker: Color?, onPage: (String) -> Unit) {
    Section(title, emptyList(), marker)
    Links(ids.mapNotNull(content::muscle).map { Topic.muscle(it.id) to it.shortName }, onPage)
}

@Composable
fun BoneScreen(content: Content, b: Bone, variant: Variant, onVariant: (Variant) -> Unit, onPage: (String) -> Unit, onBack: () -> Unit) {
    val colors = LocalAnatomy.current
    Page(Topic.of(content, Topic.bone(b.id))!!, variant, onVariant, onPage, onBack) {
        Panel {
            Section(stringResource(R.string.landmarks), b.landmarks)
            Spacer(Modifier.height(16.dp))
            Section(stringResource(R.string.connects_with), b.joints)
        }
        val joints = content.jointsOf(b)
        if (joints.isNotEmpty()) Panel {
            Section(stringResource(R.string.joints), emptyList())
            Links(joints.map { Topic.joint(it.id) to it.name }, onPage)
        }
        if (b.notes.isNotBlank()) Panel { Section(stringResource(R.string.good_to_know), listOf(b.notes)) }
        if (b.origins.isNotEmpty() || b.insertions.isNotEmpty()) Panel {
            if (b.origins.isNotEmpty()) MuscleLinks(content, stringResource(R.string.muscles_begin), b.origins, colors.origin, onPage)
            if (b.origins.isNotEmpty() && b.insertions.isNotEmpty()) Spacer(Modifier.height(12.dp))
            if (b.insertions.isNotEmpty()) MuscleLinks(content, stringResource(R.string.muscles_end), b.insertions, colors.insertion, onPage)
        }
    }
}

@Composable
fun NerveScreen(content: Content, n: Nerve, variant: Variant, onVariant: (Variant) -> Unit, onPage: (String) -> Unit, onBack: () -> Unit) {
    Page(Topic.of(content, Topic.nerve(n.id))!!, variant, onVariant, onPage, onBack) {
        Panel {
            Section(stringResource(R.string.course), listOf(n.course))
            Text(stringResource(R.string.segments, n.roots), color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodyMedium)
        }
        if (n.motor.isNotEmpty() || n.muscles.isNotEmpty() || n.sensory.isNotBlank()) Panel {
            if (n.muscles.isNotEmpty()) MuscleLinks(content, stringResource(R.string.supplies_muscles), n.muscles, null, onPage)
            if (n.motor.isNotEmpty()) {
                if (n.muscles.isNotEmpty()) Spacer(Modifier.height(12.dp))
                Section(stringResource(if (n.muscles.isEmpty()) R.string.supplies_motor else R.string.in_detail), n.motor)
            }
            if (n.sensory.isNotBlank()) {
                if (n.motor.isNotEmpty() || n.muscles.isNotEmpty()) Spacer(Modifier.height(16.dp))
                Section(stringResource(R.string.sensation), listOf(n.sensory))
            }
        }
        if (n.injury.isNotBlank()) Panel { Section(stringResource(R.string.when_injured), listOf(n.injury)) }
    }
}

/** Rubryki panelu, każda oddzielona odstępem. Puste są pomijane. */
@Composable
private fun Sections(vararg rows: Pair<Int, List<String>>) {
    val shown = rows.map { (title, lines) -> title to lines.filter { it.isNotBlank() } }.filter { it.second.isNotEmpty() }
    if (shown.isNotEmpty()) Panel {
        shown.forEachIndexed { i, (title, lines) ->
            if (i > 0) Spacer(Modifier.height(16.dp))
            Section(stringResource(title), lines)
        }
    }
}

@Composable
fun VesselScreen(content: Content, v: Vessel, variant: Variant, onVariant: (Variant) -> Unit, onPage: (String) -> Unit, onBack: () -> Unit) {
    Page(Topic.of(content, Topic.vessel(v.id))!!, variant, onVariant, onPage, onBack) {
        Sections(R.string.course to listOf(v.course))
        Sections((if (v.isVein) R.string.tributaries else R.string.branches) to v.branches, (if (v.isVein) R.string.drains else R.string.supplies) to listOf(v.area))
        Sections(R.string.good_to_know to listOf(v.notes))
    }
}

@Composable
fun OrganScreen(content: Content, o: Organ, variant: Variant, onVariant: (Variant) -> Unit, onPage: (String) -> Unit, onBack: () -> Unit) {
    Page(Topic.of(content, Topic.organ(o.id))!!, variant, onVariant, onPage, onBack) {
        Sections(R.string.location to listOf(o.location), R.string.structure to o.structure)
        Sections(R.string.function to listOf(o.function))
        Sections(R.string.blood_supply to listOf(o.blood), R.string.innervation to listOf(o.nerves))
        Sections(R.string.good_to_know to listOf(o.notes))
    }
}

@Composable
fun JointScreen(content: Content, j: Joint, variant: Variant, onVariant: (Variant) -> Unit, onPage: (String) -> Unit, onBack: () -> Unit) {
    Page(Topic.of(content, Topic.joint(j.id))!!, variant, onVariant, onPage, onBack) {
        Sections(R.string.description to listOf(j.summary), R.string.structure to j.structure)
        if (j.movements.isNotEmpty()) Panel {
            Section(stringResource(R.string.movements), emptyList())
            j.movements.forEachIndexed { i, m ->
                if (i > 0) Spacer(Modifier.height(12.dp))
                MovementRow(content, m, onPage)
            }
        }
        Sections(R.string.innervation to listOf(j.nerves))
        Sections(R.string.good_to_know to listOf(j.notes))
        val bones = content.bonesOf(j)
        if (j.joinsBones && bones.isNotEmpty()) Panel {
            Section(stringResource(R.string.bones), emptyList())
            Links(bones.map { Topic.bone(it.id) to it.name }, onPage)
        }
    }
}

/** Ruch w stawie, jego przybliżony zakres i mięśnie, które go wykonują. */
@Composable
private fun MovementRow(content: Content, m: Movement, onPage: (String) -> Unit) {
    Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
        Text(content.functions.getValue(m.function).replaceFirstChar { it.uppercase() }, Modifier.weight(1f), style = MaterialTheme.typography.bodyLarge)
        if (m.range.isNotEmpty()) Text(m.range, style = MaterialTheme.typography.titleMedium)
    }
    Links(content.musclesFor(m.function).map { Topic.muscle(it.id) to it.shortName }, onPage)
}
