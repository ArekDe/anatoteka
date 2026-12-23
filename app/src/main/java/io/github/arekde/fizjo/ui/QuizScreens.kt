package io.github.arekde.fizjo.ui

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.unit.dp
import io.github.arekde.fizjo.QuizState
import io.github.arekde.fizjo.R
import io.github.arekde.fizjo.data.Content
import io.github.arekde.fizjo.study.CardKind

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun QuizSetupScreen(content: Content, onStart: (Set<String>) -> Unit) {
    var chosen by rememberSaveable { mutableStateOf(emptyList<String>()) }
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp)) {
        ScreenTitle("Quiz", Modifier.padding(start = 4.dp, bottom = 4.dp))
        Text(
            "10 pytań o rysunki, przyczepy, unerwienie i działanie mięśni.",
            Modifier.padding(start = 4.dp), color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        Text("Z czego pytać?", Modifier.padding(start = 4.dp, top = 24.dp, bottom = 4.dp), style = MaterialTheme.typography.titleSmall)
        FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            FilterChip(chosen.isEmpty(), { chosen = emptyList() }, { Text("Wszystkie działy") })
            content.groups.forEach { g ->
                FilterChip(g.id in chosen, { chosen = if (g.id in chosen) chosen - g.id else chosen + g.id }, { Text(g.name) })
            }
        }
        Spacer(Modifier.height(24.dp))
        Button(
            { onStart(chosen.toSet().ifEmpty { content.groups.map { it.id }.toSet() }) },
            Modifier.fillMaxWidth().heightIn(min = 52.dp),
        ) { Text("Zacznij quiz") }
    }
}

@Composable
fun QuizScreen(content: Content, s: QuizState?, onAnswer: (Int) -> Unit, onNext: () -> Unit, onMuscle: (String) -> Unit, onClose: () -> Unit) {
    if (s == null) return
    Column(Modifier.fillMaxSize()) {
        Row(Modifier.fillMaxWidth().padding(8.dp), verticalAlignment = Alignment.CenterVertically) {
            IconButton(onClose) { AppIcon(R.drawable.ic_close, "Zakończ quiz") }
            LinearProgressIndicator(
                { s.answers.size.toFloat() / s.questions.size.coerceAtLeast(1) },
                Modifier.weight(1f).padding(horizontal = 8.dp), trackColor = MaterialTheme.colorScheme.surfaceVariant, drawStopIndicator = {},
            )
            Text("${minOf(s.index + 1, s.questions.size)} / ${s.questions.size}", Modifier.padding(end = 12.dp), style = MaterialTheme.typography.labelLarge)
        }
        if (s.finished) QuizResult(s, onMuscle, onClose) else key(s.index) { QuestionView(content, s, onAnswer, onNext) }
    }
}

@Composable
private fun QuestionView(content: Content, s: QuizState, onAnswer: (Int) -> Unit, onNext: () -> Unit) {
    val q = s.current ?: return
    Column(Modifier.fillMaxSize().padding(horizontal = 16.dp)) {
        Column(Modifier.weight(1f).verticalScroll(rememberScrollState())) {
            if (q.kind == CardKind.IMAGE) {
                Text(q.kind.label, Modifier.padding(4.dp), style = MaterialTheme.typography.headlineSmall)
                Plate(q.image.orEmpty(), "Rysunek mięśnia do rozpoznania", 320.dp, Modifier.padding(vertical = 8.dp))
            } else {
                val title = if (q.kind == CardKind.FUNCTION) "Główne działanie" else q.kind.label
                Text(title, Modifier.padding(start = 4.dp, top = 8.dp), style = MaterialTheme.typography.titleSmall, color = MaterialTheme.colorScheme.primary)
                Text(q.muscle.pl, Modifier.padding(start = 4.dp), style = MaterialTheme.typography.headlineSmall)
                Text(q.muscle.lat, Modifier.padding(start = 4.dp, bottom = 16.dp), style = LatinStyle, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                q.options.forEachIndexed { i, text -> Option(text, i, q.correct, s.chosen) { onAnswer(i) } }
            }
            if (s.chosen != null && s.chosen != q.correct && q.kind == CardKind.FUNCTION) Text(
                "Wszystkie działania: ${content.functionTexts(q.muscle).joinToString(", ")}.",
                Modifier.padding(horizontal = 4.dp, vertical = 12.dp), color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            Spacer(Modifier.height(16.dp))
        }
        Button(onNext, Modifier.fillMaxWidth().padding(vertical = 16.dp).heightIn(min = 56.dp), enabled = s.chosen != null) {
            Text(if (s.index == s.questions.lastIndex) "Zobacz wynik" else "Dalej")
        }
    }
}

@Composable
private fun Option(text: String, index: Int, correct: Int, chosen: Int?, onClick: () -> Unit) {
    val a = LocalAnatomy.current
    // Wynik widać po kolorze, ikonie i opisie, więc nie zależy od rozróżniania barw.
    val (color, icon, state) = when {
        chosen == null -> Triple(MaterialTheme.colorScheme.outlineVariant, null, "")
        index == correct -> Triple(a.good, R.drawable.ic_check, "poprawna odpowiedź")
        index == chosen -> Triple(a.bad, R.drawable.ic_close, "Twoja odpowiedź, błędna")
        else -> Triple(MaterialTheme.colorScheme.outlineVariant, null, "")
    }
    Surface(
        onClick, Modifier.fillMaxWidth().semantics { if (state.isNotEmpty()) stateDescription = state }, enabled = chosen == null,
        shape = RoundedCornerShape(14.dp), color = MaterialTheme.colorScheme.surfaceContainerLow,
        border = BorderStroke(if (icon != null) 2.dp else 1.dp, color),
    ) {
        Row(Modifier.heightIn(min = 56.dp).padding(horizontal = 16.dp, vertical = 12.dp), verticalAlignment = Alignment.CenterVertically) {
            Text(text.replaceFirstChar { it.uppercase() }, Modifier.weight(1f), style = MaterialTheme.typography.bodyLarge)
            if (icon != null) Icon(painterResource(icon), null, tint = color)
        }
    }
}

@Composable
private fun QuizResult(s: QuizState, onMuscle: (String) -> Unit, onClose: () -> Unit) {
    val good = s.answers.count { it }
    val wrong = s.questions.zip(s.answers).filter { !it.second }.map { it.first }
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp)) {
        ScreenTitle("Wynik: $good z ${s.questions.size}", Modifier.padding(4.dp))
        Text(
            if (wrong.isEmpty()) "Bez błędu." else "Do powtórki. Stuknij mięsień, aby zobaczyć go w atlasie:",
            Modifier.padding(start = 4.dp, bottom = 12.dp), color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        if (wrong.isNotEmpty()) Panel(padding = PaddingValues(vertical = 4.dp)) {
            wrong.forEach { q ->
                TextButton({ onMuscle(q.muscle.id) }, Modifier.fillMaxWidth(), shape = RoundedCornerShape(8.dp)) {
                    Column(Modifier.fillMaxWidth()) {
                        Text(q.muscle.pl, style = MaterialTheme.typography.titleMedium)
                        Text(
                            (if (q.kind == CardKind.IMAGE) "Rozpoznanie na rysunku" else "${q.kind.label}: ${q.options[q.correct]}"),
                            style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                }
            }
        }
        Spacer(Modifier.height(16.dp))
        Button(onClose, Modifier.fillMaxWidth().heightIn(min = 52.dp)) { Text("Zakończ") }
    }
}
