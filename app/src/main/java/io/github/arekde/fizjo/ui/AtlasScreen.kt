package io.github.arekde.fizjo.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.FilterChip
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import io.github.arekde.fizjo.R
import io.github.arekde.fizjo.data.Content
import io.github.arekde.fizjo.data.Muscle

@Composable
fun AtlasScreen(content: Content, onMuscle: (String) -> Unit) {
    var query by rememberSaveable { mutableStateOf("") }
    var group by rememberSaveable { mutableStateOf<String?>(null) }
    val found = remember(query, group) { content.search(query, group) }

    Column(Modifier.fillMaxSize()) {
        ScreenTitle("Atlas mięśni", Modifier.padding(start = 20.dp, top = 16.dp, bottom = 12.dp))
        OutlinedTextField(
            value = query,
            onValueChange = { query = it },
            modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp),
            placeholder = { Text("Nazwa polska, łacińska albo nerw") },
            leadingIcon = { AppIcon(R.drawable.ic_search, null) },
            trailingIcon = {
                if (query.isNotEmpty()) IconButton({ query = "" }) { AppIcon(R.drawable.ic_close, "Wyczyść") }
            },
            singleLine = true,
            shape = RoundedCornerShape(14.dp),
        )
        GroupChips(content, selected = setOfNotNull(group), allSelected = group == null, onAll = { group = null }) {
            group = if (group == it) null else it
        }
        LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(bottom = 24.dp)) {
            if (found.isEmpty()) item {
                Text(
                    "Nie ma takiego mięśnia w kończynie górnej. Sprawdź pisownię albo wybierz inny dział.",
                    Modifier.padding(20.dp), color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            for (g in content.groups) {
                val rows = found.filter { it.group == g.id }
                if (rows.isEmpty()) continue
                item(key = "g_${g.id}") {
                    Text(
                        g.name, Modifier.padding(start = 20.dp, end = 20.dp, top = 20.dp, bottom = 6.dp).semantics { heading() },
                        style = MaterialTheme.typography.titleSmall, color = MaterialTheme.colorScheme.primary,
                    )
                }
                items(rows, key = { it.id }) { MuscleRow(it) { onMuscle(it.id) } }
            }
        }
    }
}

@Composable
fun GroupChips(content: Content, selected: Set<String>, allSelected: Boolean, onAll: () -> Unit, onToggle: (String) -> Unit) {
    Row(
        Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()).padding(horizontal = 16.dp, vertical = 8.dp),
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        FilterChip(allSelected, onAll, { Text("Wszystkie") })
        content.groups.forEach { g -> FilterChip(g.id in selected, { onToggle(g.id) }, { Text(g.name) }) }
    }
}

@Composable
fun MuscleRow(m: Muscle, onClick: () -> Unit) {
    Row(
        Modifier.fillMaxWidth().clickable(onClick = onClick).padding(horizontal = 20.dp, vertical = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(16.dp),
    ) {
        AssetImage(
            "mini/${m.id}.webp", null,
            Modifier.size(60.dp).clip(RoundedCornerShape(12.dp)).background(LocalAnatomy.current.plate), ContentScale.Crop,
        )
        Column(Modifier.weight(1f)) {
            Text(m.shortName, style = MaterialTheme.typography.titleMedium)
            Text(m.lat, style = LatinStyle, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}
