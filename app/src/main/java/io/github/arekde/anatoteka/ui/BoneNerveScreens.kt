package io.github.arekde.anatoteka.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.FlowRow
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
import io.github.arekde.anatoteka.data.Nerve
import io.github.arekde.anatoteka.three.Quality

/** Wspólny układ strony: nazwa, podgląd 3D i opis. */
@Composable
private fun Page(topic: Topic, quality: Quality, onPage: (String) -> Unit, onBack: () -> Unit, body: @Composable () -> Unit) {
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState())) {
        IconButton(onBack, Modifier.padding(start = 8.dp, top = 8.dp)) { AppIcon(R.drawable.ic_back, stringResource(R.string.back)) }
        Column(Modifier.padding(horizontal = 20.dp)) {
            ScreenTitle(topic.title)
            Text(topic.latin, style = LatinStyle, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        Spacer(Modifier.height(16.dp))
        ViewerCard(topic.focus, topic.view, topic.options, topic.title, quality) { onPage("model/${topic.route}") }
        if (topic.note.isNotBlank()) Text(
            topic.note, Modifier.padding(start = 20.dp, end = 20.dp, top = 8.dp),
            style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) { body() }
    }
}

@Composable
private fun MuscleLinks(content: Content, title: String, ids: List<String>, marker: Color?, onPage: (String) -> Unit) {
    Section(title, emptyList(), marker)
    FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        ids.mapNotNull(content::muscle).forEach { m -> AssistChip({ onPage(Topic.muscle(m.id)) }, { Text(m.shortName) }) }
    }
}

@Composable
fun BoneScreen(content: Content, b: Bone, quality: Quality, onPage: (String) -> Unit, onBack: () -> Unit) {
    val colors = LocalAnatomy.current
    Page(Topic.of(content, Topic.bone(b.id))!!, quality, onPage, onBack) {
        Panel {
            Section(stringResource(R.string.landmarks), b.landmarks)
            Spacer(Modifier.height(16.dp))
            Section(stringResource(R.string.connects_with), b.joints)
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
fun NerveScreen(content: Content, n: Nerve, quality: Quality, onPage: (String) -> Unit, onBack: () -> Unit) {
    Page(Topic.of(content, Topic.nerve(n.id))!!, quality, onPage, onBack) {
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
