package io.github.arekde.anatoteka.ui

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.TextAutoSize
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.FilledTonalButton
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.SegmentedButton
import androidx.compose.material3.SegmentedButtonDefaults
import androidx.compose.material3.SingleChoiceSegmentedButtonRow
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import io.github.arekde.anatoteka.DashboardState
import io.github.arekde.anatoteka.R
import io.github.arekde.anatoteka.StudyState
import io.github.arekde.anatoteka.data.Attachment
import io.github.arekde.anatoteka.data.Content
import io.github.arekde.anatoteka.data.Muscle
import io.github.arekde.anatoteka.srs.Rating
import io.github.arekde.anatoteka.study.CardKind
import io.github.arekde.anatoteka.study.DeckCounts
import io.github.arekde.anatoteka.study.Flashcard

@Composable
fun DecksScreen(content: Content, state: DashboardState?, onSettings: () -> Unit, onNewPerDay: (Int) -> Unit, onStart: (String?) -> Unit) {
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(start = 16.dp, end = 16.dp, top = 12.dp, bottom = 16.dp)) {
        MainTitle(stringResource(R.string.tab_cards), onSettings, Modifier.padding(start = 4.dp, bottom = 8.dp))
        if (state == null) return@Column
        val today = state.all.due + state.all.new
        Panel(padding = PaddingValues(20.dp)) {
            if (today > 0) {
                Text(plural(R.plurals.cards_today, today), style = MaterialTheme.typography.headlineSmall)
                Text(
                    stringResource(R.string.reviews_and_new, state.all.due, state.all.new),
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                Spacer(Modifier.height(16.dp))
                Button({ onStart(null) }, Modifier.fillMaxWidth().heightIn(min = 52.dp)) { Text(stringResource(R.string.start_study)) }
            } else {
                Text(stringResource(R.string.all_done), style = MaterialTheme.typography.headlineSmall)
                Text(
                    stringResource(R.string.reviews_return),
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
        Text(stringResource(R.string.new_per_day), Modifier.padding(start = 4.dp, top = 24.dp, bottom = 8.dp), style = MaterialTheme.typography.titleSmall)
        NewPerDayPicker(state.newPerDay, onNewPerDay)
        Text(stringResource(R.string.study_part), Modifier.padding(start = 4.dp, top = 24.dp, bottom = 8.dp), style = MaterialTheme.typography.titleSmall)
        var open by rememberSaveable { mutableStateOf<String?>(null) }
        content.regions.forEach { r ->
            Panel(Modifier.padding(bottom = 12.dp), PaddingValues(vertical = 4.dp)) {
                DeckRow(r.name, state.groups.getValue(r.id)) { onStart(r.id) }
                TextButton({ open = r.id.takeIf { it != open } }, Modifier.padding(horizontal = 4.dp)) { Text(stringResource(if (open == r.id) R.string.hide_sections else R.string.choose_section)) }
                if (open == r.id) content.groups.filter { it.region == r.id }.forEach { g ->
                    HorizontalDivider(Modifier.padding(horizontal = 16.dp), color = MaterialTheme.colorScheme.outlineVariant)
                    DeckRow(g.name, state.groups.getValue(g.id)) { onStart(g.id) }
                }
            }
        }
    }
}

@Composable
fun NewPerDayPicker(selected: Int, onSelect: (Int) -> Unit) {
    val options = listOf(5, 15, 30, 50)
    SingleChoiceSegmentedButtonRow(Modifier.fillMaxWidth()) {
        options.forEachIndexed { i, n ->
            SegmentedButton(selected == n, { onSelect(n) }, SegmentedButtonDefaults.itemShape(i, options.size)) { Text("$n") }
        }
    }
}

@Composable
private fun DeckRow(name: String, c: DeckCounts, onClick: () -> Unit) {
    val today = c.due + c.new
    Column(Modifier.fillMaxWidth().clickable(enabled = today > 0, onClick = onClick).padding(horizontal = 16.dp, vertical = 12.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(name, Modifier.weight(1f), style = MaterialTheme.typography.bodyLarge)
            Text(
                if (today > 0) stringResource(R.string.n_today, today) else stringResource(R.string.done),
                style = MaterialTheme.typography.labelLarge,
                color = if (today > 0) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        Spacer(Modifier.height(8.dp))
        LinearProgressIndicator({ c.seen.toFloat() / c.total }, Modifier.fillMaxWidth(), trackColor = MaterialTheme.colorScheme.surfaceVariant, drawStopIndicator = {})
        Text(
            stringResource(R.string.seen_of, c.seen, c.total), Modifier.padding(top = 4.dp),
            style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
    }
}

@Composable
fun StudyScreen(content: Content, s: StudyState, onReveal: () -> Unit, onRate: (Rating) -> Unit, onClose: () -> Unit) {
    Column(Modifier.fillMaxSize()) {
        Row(Modifier.fillMaxWidth().padding(horizontal = 8.dp, vertical = 8.dp), verticalAlignment = Alignment.CenterVertically) {
            IconButton(onClose) { AppIcon(R.drawable.ic_close, stringResource(R.string.end_study)) }
            val left = s.remaining?.let { it.due + it.new } ?: 0
            LinearProgressIndicator(
                { if (s.done + left == 0) 1f else s.done.toFloat() / (s.done + left) },
                Modifier.weight(1f).padding(horizontal = 8.dp), trackColor = MaterialTheme.colorScheme.surfaceVariant, drawStopIndicator = {},
            )
            Text("$left", Modifier.widthIn(min = 40.dp), textAlign = TextAlign.Center, style = MaterialTheme.typography.labelLarge)
        }
        val card = s.card
        when {
            card != null -> CardFace(content, card, s, onReveal, onRate)
            s.finished -> Finished(s.done, onClose)
        }
    }
}

@Composable
private fun Finished(done: Int, onClose: () -> Unit) {
    Column(
        Modifier.fillMaxSize().padding(32.dp), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.Center,
    ) {
        Text(stringResource(R.string.all_done), style = MaterialTheme.typography.headlineMedium)
        Spacer(Modifier.height(8.dp))
        Text(
            if (done > 0) plural(R.plurals.answers_given, done) else stringResource(R.string.nothing_due),
            color = MaterialTheme.colorScheme.onSurfaceVariant, textAlign = TextAlign.Center,
        )
        Spacer(Modifier.height(24.dp))
        Button(onClose) { Text(stringResource(R.string.back_to_cards)) }
    }
}

@Composable
private fun CardFace(content: Content, card: Flashcard, s: StudyState, onReveal: () -> Unit, onRate: (Rating) -> Unit) {
    val m = card.muscle
    Column(Modifier.fillMaxSize().padding(horizontal = 16.dp)) {
        Column(Modifier.weight(1f).verticalScroll(rememberScrollState())) {
            QuestionHeader(card.kind, m)
            if (card.kind == CardKind.IMAGE) {
                Spacer(Modifier.height(12.dp))
                content.mainImage(m.id)?.let {
                    Plate(it, stringResource(R.string.muscle_to_identify), 420.dp)
                }
            }
            Spacer(Modifier.height(16.dp))
            if (s.revealed) {
                Panel {
                    when (card.kind) {
                        CardKind.IMAGE -> {
                            Text(m.name, style = MaterialTheme.typography.headlineSmall)
                            Text(m.lat, style = LatinLargeStyle, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                        CardKind.ORIGIN -> Bullets(m.origin.map(Attachment::toString), AnswerStyle)
                        CardKind.INSERTION -> Bullets(m.insertion.map(Attachment::toString), AnswerStyle)
                        CardKind.NERVE -> {
                            Bullets(listOf(m.nerveText), AnswerStyle)
                            Text(stringResource(R.string.segments, m.roots), color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                        CardKind.FUNCTION -> Bullets(content.functionTexts(m), AnswerStyle)
                    }
                }
                Spacer(Modifier.height(12.dp))
                answerImage(content, card)?.let {
                    Plate(it, null, 320.dp)
                }
                Spacer(Modifier.height(12.dp))
            }
        }
        if (s.revealed) RatingBar(s, onRate)
        else Button(onReveal, Modifier.fillMaxWidth().padding(vertical = 16.dp).heightIn(min = 56.dp)) { ButtonText(stringResource(R.string.show_answer)) }
    }
}

/** O co pytamy: najpierw mięsień, potem pytanie całym zdaniem, a pod nim fachowy termin w kolorze przyczepu z rysunków. */
@Composable
fun QuestionHeader(kind: CardKind, m: Muscle, term: String = stringResource(kind.label)) {
    if (kind != CardKind.IMAGE) Panel(Modifier.padding(top = 4.dp, bottom = 16.dp)) {
        Text(m.name, style = MaterialTheme.typography.headlineSmall)
        Text(m.lat, style = LatinLargeStyle, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
    Text(stringResource(kind.question(m)), Modifier.padding(horizontal = 4.dp).semantics { heading() }, style = MaterialTheme.typography.headlineMedium)
    if (kind != CardKind.IMAGE) Text(
        term, Modifier.padding(start = 4.dp, end = 4.dp, top = 4.dp),
        style = MaterialTheme.typography.titleLarge.copy(fontSize = 18.sp), color = kindColor(kind),
    )
}

@Composable
fun ButtonText(text: String) = Text(text, style = MaterialTheme.typography.titleMedium)

/** Przy przyczepach odpowiedź pokazuje też miejsce na kości, a przy pozostałych sam mięsień. */
private fun answerImage(content: Content, card: Flashcard): String? {
    val id = card.muscle.id
    return when (card.kind) {
        CardKind.IMAGE -> null
        CardKind.ORIGIN -> content.attachmentImage(id, origin = true) ?: content.mainImage(id)
        CardKind.INSERTION -> content.attachmentImage(id, origin = false) ?: content.mainImage(id)
        CardKind.NERVE, CardKind.FUNCTION -> content.mainImage(id)
    }
}

@Composable
private fun kindColor(k: CardKind) = when (k) {
    CardKind.ORIGIN -> LocalAnatomy.current.origin
    CardKind.INSERTION -> LocalAnatomy.current.insertion
    else -> MaterialTheme.colorScheme.primary
}

// Cztery przyciski w rzędzie: przy dużej czcionce napis ma się zmniejszyć, a nie urwać.
private val SHRINK = TextAutoSize.StepBased(9.sp, 16.sp, 0.5.sp)
private val SHRINK_SMALL = TextAutoSize.StepBased(8.sp, 13.sp, 0.5.sp)

@Composable
private fun RatingBar(s: StudyState, onRate: (Rating) -> Unit) {
    Column(Modifier.padding(vertical = 12.dp)) {
        Text(
            stringResource(R.string.how_did_it_go), Modifier.padding(start = 4.dp, bottom = 8.dp),
            style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            for ((rating, label) in listOf(Rating.AGAIN to R.string.rate_again, Rating.HARD to R.string.rate_hard, Rating.GOOD to R.string.rate_good, Rating.EASY to R.string.rate_easy)) {
                val due = s.outcomes[rating]?.due ?: continue
                FilledTonalButton(
                    { onRate(rating) }, Modifier.weight(1f).heightIn(min = 60.dp),
                    shape = RoundedCornerShape(14.dp), contentPadding = PaddingValues(horizontal = 2.dp, vertical = 6.dp),
                ) {
                    Column(horizontalAlignment = Alignment.CenterHorizontally) {
                        Text(stringResource(label), autoSize = SHRINK, style = MaterialTheme.typography.labelLarge, maxLines = 1)
                        Text(intervalLabel(due - s.shownAt), autoSize = SHRINK_SMALL, style = MaterialTheme.typography.labelSmall, maxLines = 1)
                    }
                }
            }
        }
    }
}
