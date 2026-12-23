package io.github.arekde.anatoteka.ui

import androidx.annotation.StringRes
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
import androidx.compose.material3.SegmentedButton
import androidx.compose.material3.SegmentedButtonDefaults
import androidx.compose.material3.SingleChoiceSegmentedButtonRow
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import io.github.arekde.anatoteka.R
import io.github.arekde.anatoteka.data.Content
import io.github.arekde.anatoteka.data.Group
import io.github.arekde.anatoteka.data.Muscle

private enum class Section(@param:StringRes val label: Int, @param:StringRes val title: Int, @param:StringRes val hint: Int, @param:StringRes val missing: Int) {
    MUSCLES(R.string.muscles, R.string.atlas_muscles, R.string.hint_muscles, R.string.missing_muscle),
    BONES(R.string.bones, R.string.atlas_bones, R.string.hint_bones, R.string.missing_bone),
    NERVES(R.string.nerves, R.string.atlas_nerves, R.string.hint_nerves, R.string.missing_nerve),
}

private class Entry(val route: String, val title: String, val latin: String, val image: String, val group: String)

@Composable
fun AtlasScreen(content: Content, onSettings: () -> Unit, onPage: (String) -> Unit) {
    var section by rememberSaveable { mutableStateOf(Section.MUSCLES) }
    var query by rememberSaveable { mutableStateOf("") }
    var group by rememberSaveable { mutableStateOf<String?>(null) }
    val groups = when (section) { Section.MUSCLES -> content.groups; Section.BONES -> content.boneRegions; Section.NERVES -> content.nerveRegions }
    val found = remember(section, query, group) {
        when (section) {
            Section.MUSCLES -> content.search(query, group).map { Entry(Topic.muscle(it.id), it.shortName, it.lat, "mini/${it.id}.webp", it.group) }
            Section.BONES -> content.searchBones(query, group).map { Entry(Topic.bone(it.id), it.name, it.lat, "mini/kosc_${it.id}.webp", it.region) }
            Section.NERVES -> content.searchNerves(query, group).map { Entry(Topic.nerve(it.id), it.name, it.lat, "mini/nerw_${it.id}.webp", it.region) }
        }
    }

    Column(Modifier.fillMaxSize()) {
        MainTitle(stringResource(section.title), onSettings, Modifier.padding(start = 20.dp, end = 8.dp, top = 12.dp, bottom = 4.dp))
        SingleChoiceSegmentedButtonRow(Modifier.fillMaxWidth().padding(horizontal = 16.dp)) {
            Section.entries.forEachIndexed { i, s ->
                SegmentedButton(section == s, { section = s; group = null }, SegmentedButtonDefaults.itemShape(i, Section.entries.size), icon = {}) { Text(stringResource(s.label)) }
            }
        }
        OutlinedTextField(
            value = query,
            onValueChange = { query = it },
            modifier = Modifier.fillMaxWidth().padding(start = 16.dp, end = 16.dp, top = 8.dp),
            placeholder = { Text(stringResource(section.hint), maxLines = 1, overflow = TextOverflow.Ellipsis) },
            leadingIcon = { AppIcon(R.drawable.ic_search, null) },
            trailingIcon = {
                if (query.isNotEmpty()) IconButton({ query = "" }) { AppIcon(R.drawable.ic_close, stringResource(R.string.clear)) }
            },
            singleLine = true,
            shape = RoundedCornerShape(14.dp),
        )
        if (section != Section.MUSCLES) GroupChips(groups, group) { group = it }
        else {
            // Działów mięśni jest dużo, więc najpierw wybiera się okolicę ciała, a potem dział.
            val region = group?.let { g -> content.groups.find { it.id == g }?.region ?: g }
            GroupChips(content.regions, region) { group = it }
            if (region != null) GroupChips(groups.filter { it.region == region }, group.takeIf { it != region }, all = stringResource(R.string.whole_region)) { group = it ?: region }
        }
        // Osobna lista dla każdego działu, żeby nowy zaczynał się od góry.
        key(section) {
            LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(bottom = 24.dp)) {
                if (query.isBlank() && group == null) when (section) {
                    Section.MUSCLES -> item { WholeBody(stringResource(R.string.all_muscles_3d), "mini/miesnie.webp") { onPage("model/${Topic.ALL_MUSCLES}") } }
                    Section.BONES -> item { WholeBody(stringResource(R.string.skeleton_3d), "mini/szkielet.webp") { onPage("model/${Topic.SKELETON}") } }
                    Section.NERVES -> item { WholeBody(stringResource(R.string.all_nerves_3d), "mini/nerwy.webp") { onPage("model/${Topic.ALL_NERVES}") } }
                }
                if (found.isEmpty()) item {
                    Text(stringResource(section.missing), Modifier.padding(20.dp), color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
                for (g in groups) {
                    val rows = found.filter { it.group == g.id }
                    if (rows.isEmpty()) continue
                    item(key = "g_${g.id}") {
                        Text(
                            g.name, Modifier.padding(start = 20.dp, end = 20.dp, top = 20.dp, bottom = 6.dp).semantics { heading() },
                            style = MaterialTheme.typography.titleSmall, color = MaterialTheme.colorScheme.primary,
                        )
                    }
                    items(rows, key = { it.route }) { EntryRow(it.title, it.latin, it.image) { onPage(it.route) } }
                }
            }
        }
    }
}

@Composable
private fun WholeBody(title: String, image: String, onClick: () -> Unit) {
    Surface(
        onClick, Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 8.dp),
        shape = RoundedCornerShape(16.dp), color = MaterialTheme.colorScheme.primaryContainer,
    ) {
        Row(Modifier.padding(12.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(16.dp)) {
            AssetImage(image, null, Modifier.size(72.dp).clip(RoundedCornerShape(12.dp)).background(LocalAnatomy.current.plate), ContentScale.Crop)
            Text(title, Modifier.weight(1f), style = MaterialTheme.typography.titleMedium)
        }
    }
}

@Composable
private fun GroupChips(groups: List<Group>, selected: String?, all: String = stringResource(R.string.all), onSelect: (String?) -> Unit) {
    Row(
        Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()).padding(horizontal = 16.dp, vertical = 4.dp),
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        FilterChip(selected == null, { onSelect(null) }, { Text(all) })
        groups.forEach { g -> FilterChip(g.id == selected, { onSelect(g.id.takeIf { it != selected }) }, { Text(g.name) }) }
    }
}

@Composable
fun MuscleRow(m: Muscle, onClick: () -> Unit) = EntryRow(m.shortName, m.lat, "mini/${m.id}.webp", onClick)

@Composable
private fun EntryRow(title: String, latin: String, image: String, onClick: () -> Unit) {
    Row(
        Modifier.fillMaxWidth().clickable(onClick = onClick).padding(horizontal = 20.dp, vertical = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(16.dp),
    ) {
        AssetImage(image, null, Modifier.size(60.dp).clip(RoundedCornerShape(12.dp)).background(LocalAnatomy.current.plate), ContentScale.Crop)
        Column(Modifier.weight(1f)) {
            Text(title, style = MaterialTheme.typography.titleMedium)
            Text(latin, style = LatinStyle, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}
