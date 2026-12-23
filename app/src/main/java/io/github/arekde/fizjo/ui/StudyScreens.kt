package io.github.arekde.fizjo.ui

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
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import io.github.arekde.fizjo.DashboardState
import io.github.arekde.fizjo.R
import io.github.arekde.fizjo.StudyState
import io.github.arekde.fizjo.data.Content
import io.github.arekde.fizjo.srs.Rating
import io.github.arekde.fizjo.study.CardKind
import io.github.arekde.fizjo.study.DeckCounts
import io.github.arekde.fizjo.study.Flashcard

@Composable
fun DecksScreen(content: Content, state: DashboardState?, onNewPerDay: (Int) -> Unit, onStart: (String?) -> Unit) {
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(horizontal = 16.dp, vertical = 16.dp)) {
        ScreenTitle("Fiszki", Modifier.padding(start = 4.dp, bottom = 12.dp))
        if (state == null) return@Column
        val today = state.all.due + state.all.new
        Panel(padding = PaddingValues(20.dp)) {
            if (today > 0) {
                Text(plural(today, "fiszka na dziś", "fiszki na dziś", "fiszek na dziś"), style = MaterialTheme.typography.headlineSmall)
                Text(
                    "Powtórki: ${state.all.due}, nowe: ${state.all.new}",
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                Spacer(Modifier.height(16.dp))
                Button({ onStart(null) }, Modifier.fillMaxWidth().heightIn(min = 52.dp)) { Text("Zacznij naukę") }
            } else {
                Text("Na dziś wszystko", style = MaterialTheme.typography.headlineSmall)
                Text(
                    "Następne powtórki pojawią się same, kiedy przyjdzie na nie pora.",
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
        Text("Nowe fiszki dziennie", Modifier.padding(start = 4.dp, top = 24.dp, bottom = 8.dp), style = MaterialTheme.typography.titleSmall)
        val options = listOf(5, 15, 30, 50)
        SingleChoiceSegmentedButtonRow(Modifier.fillMaxWidth()) {
            options.forEachIndexed { i, n ->
                SegmentedButton(state.newPerDay == n, { onNewPerDay(n) }, SegmentedButtonDefaults.itemShape(i, options.size)) { Text("$n") }
            }
        }
        Text("Ucz się jednego działu", Modifier.padding(start = 4.dp, top = 24.dp, bottom = 8.dp), style = MaterialTheme.typography.titleSmall)
        Panel(padding = PaddingValues(vertical = 4.dp)) {
            content.groups.forEachIndexed { i, g ->
                if (i > 0) HorizontalDivider(Modifier.padding(horizontal = 16.dp), color = MaterialTheme.colorScheme.outlineVariant)
                DeckRow(g.name, state.groups.getValue(g.id)) { onStart(g.id) }
            }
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
                if (today > 0) "$today na dziś" else "zrobione",
                style = MaterialTheme.typography.labelLarge,
                color = if (today > 0) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        Spacer(Modifier.height(8.dp))
        LinearProgressIndicator({ c.seen.toFloat() / c.total }, Modifier.fillMaxWidth(), trackColor = MaterialTheme.colorScheme.surfaceVariant, drawStopIndicator = {})
        Text(
            "Poznane: ${c.seen} z ${c.total}", Modifier.padding(top = 4.dp),
            style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
    }
}

@Composable
fun StudyScreen(content: Content, s: StudyState, onReveal: () -> Unit, onRate: (Rating) -> Unit, onClose: () -> Unit) {
    Column(Modifier.fillMaxSize()) {
        Row(Modifier.fillMaxWidth().padding(horizontal = 8.dp, vertical = 8.dp), verticalAlignment = Alignment.CenterVertically) {
            IconButton(onClose) { AppIcon(R.drawable.ic_close, "Zakończ naukę") }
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
        Text("Na dziś wszystko", style = MaterialTheme.typography.headlineMedium)
        Spacer(Modifier.height(8.dp))
        Text(
            if (done > 0) "Za Tobą ${plural(done, "odpowiedź", "odpowiedzi", "odpowiedzi")}." else "W tym dziale nie ma teraz nic do powtórki.",
            color = MaterialTheme.colorScheme.onSurfaceVariant, textAlign = TextAlign.Center,
        )
        Spacer(Modifier.height(24.dp))
        Button(onClose) { Text("Wróć do fiszek") }
    }
}

@Composable
private fun CardFace(content: Content, card: Flashcard, s: StudyState, onReveal: () -> Unit, onRate: (Rating) -> Unit) {
    val m = card.muscle
    Column(Modifier.fillMaxSize().padding(horizontal = 16.dp)) {
        Column(Modifier.weight(1f).verticalScroll(rememberScrollState())) {
            Text(card.kind.label, Modifier.padding(start = 4.dp, top = 8.dp), style = MaterialTheme.typography.titleSmall, color = kindColor(card.kind))
            if (card.kind == CardKind.IMAGE) {
                Spacer(Modifier.height(12.dp))
                content.mainImage(m.id)?.let {
                    Plate(it, "Rysunek mięśnia do rozpoznania", 420.dp)
                }
            } else {
                Text(m.pl, Modifier.padding(start = 4.dp, top = 4.dp), style = MaterialTheme.typography.headlineMedium)
                Text(m.lat, Modifier.padding(start = 4.dp), style = LatinStyle, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            Spacer(Modifier.height(16.dp))
            if (s.revealed) {
                Panel {
                    when (card.kind) {
                        CardKind.IMAGE -> {
                            Text(m.pl, style = MaterialTheme.typography.titleLarge)
                            Text(m.lat, style = LatinStyle, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                        CardKind.ORIGIN -> Bullets(m.origin)
                        CardKind.INSERTION -> Bullets(m.insertion)
                        CardKind.NERVE -> {
                            Bullets(listOf(m.nerveText))
                            Text("Segmenty: ${m.roots}", color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                        CardKind.FUNCTION -> Bullets(content.functionTexts(m))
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
        else Button(onReveal, Modifier.fillMaxWidth().padding(vertical = 16.dp).heightIn(min = 56.dp)) { Text("Pokaż odpowiedź") }
    }
}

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

@Composable
private fun RatingBar(s: StudyState, onRate: (Rating) -> Unit) {
    Column(Modifier.padding(vertical = 12.dp)) {
        Text(
            "Jak poszło? Pod oceną widać, kiedy fiszka wróci.", Modifier.padding(start = 4.dp, bottom = 8.dp),
            style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            for ((rating, label) in listOf(Rating.AGAIN to "Nie wiem", Rating.HARD to "Trudne", Rating.GOOD to "Dobrze", Rating.EASY to "Łatwe")) {
                val due = s.outcomes[rating]?.due ?: continue
                FilledTonalButton(
                    { onRate(rating) }, Modifier.weight(1f).heightIn(min = 60.dp),
                    shape = RoundedCornerShape(14.dp), contentPadding = PaddingValues(horizontal = 2.dp, vertical = 6.dp),
                ) {
                    Column(horizontalAlignment = Alignment.CenterHorizontally) {
                        Text(label, style = MaterialTheme.typography.labelLarge, maxLines = 1)
                        Text(intervalLabel(due - s.shownAt), style = MaterialTheme.typography.labelSmall, maxLines = 1)
                    }
                }
            }
        }
    }
}
