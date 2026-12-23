package io.github.arekde.anatoteka.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.IntrinsicSize
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import io.github.arekde.anatoteka.DashboardState
import io.github.arekde.anatoteka.R
import io.github.arekde.anatoteka.data.Content

@Composable
fun ProgressScreen(content: Content, s: DashboardState?, onSettings: () -> Unit) {
    Column(
        Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(start = 16.dp, end = 16.dp, top = 12.dp, bottom = 16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        MainTitle(stringResource(R.string.tab_progress), onSettings, Modifier.padding(start = 4.dp))
        if (s == null) return@Column
        Row(Modifier.height(IntrinsicSize.Min), Arrangement.spacedBy(12.dp)) {
            Panel(Modifier.weight(1f).fillMaxHeight()) {
                Text(plural(R.plurals.days, s.streak), style = MaterialTheme.typography.headlineSmall)
                Text(stringResource(R.string.streak), color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            Panel(Modifier.weight(1f).fillMaxHeight()) {
                Text(plural(R.plurals.ratings, s.reviewsToday), style = MaterialTheme.typography.headlineSmall)
                Text(stringResource(R.string.ratings_today), color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
        Panel {
            Text(stringResource(R.string.tab_cards), style = MaterialTheme.typography.titleMedium)
            Spacer(Modifier.height(8.dp))
            Bar(stringResource(R.string.seen), s.all.seen, s.all.total)
            Spacer(Modifier.height(12.dp))
            Bar(stringResource(R.string.mastered), s.all.mastered, s.all.total)
            Text(
                stringResource(R.string.mastered_note), Modifier.padding(top = 8.dp),
                style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        Panel {
            Text(stringResource(R.string.weakest), style = MaterialTheme.typography.titleMedium)
            Spacer(Modifier.height(8.dp))
            if (s.weakest.isEmpty()) Text(stringResource(R.string.weakest_empty), color = MaterialTheme.colorScheme.onSurfaceVariant)
            s.weakest.take(3).forEach {
                Row(Modifier.fillMaxWidth().padding(vertical = 4.dp), Arrangement.spacedBy(8.dp)) {
                    Text(content.groupName(it.group), Modifier.weight(1f))
                    Text(stringResource(R.string.percent_good, it.percent), style = MaterialTheme.typography.labelLarge)
                }
            }
        }
    }
}

@Composable
private fun Bar(label: String, n: Int, total: Int) {
    Row(Modifier.fillMaxWidth().padding(bottom = 6.dp), Arrangement.spacedBy(8.dp)) {
        Text(label, Modifier.weight(1f))
        Text(stringResource(R.string.n_of_m, n, total), style = MaterialTheme.typography.labelLarge)
    }
    LinearProgressIndicator({ n.toFloat() / total }, Modifier.fillMaxWidth(), trackColor = MaterialTheme.colorScheme.surfaceVariant, drawStopIndicator = {})
}
