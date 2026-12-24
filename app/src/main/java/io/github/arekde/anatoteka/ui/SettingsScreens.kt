package io.github.arekde.anatoteka.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.RadioButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.LinkAnnotation
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.TextLinkStyles
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.style.TextDecoration
import androidx.compose.ui.text.withLink
import androidx.compose.ui.unit.dp
import io.github.arekde.anatoteka.LANGUAGES
import io.github.arekde.anatoteka.R
import io.github.arekde.anatoteka.three.Variant

@Composable
fun SettingsScreen(
    /** Kod języka; pusty oznacza ten sam co w telefonie. */
    language: String, variant: Variant, newPerDay: Int,
    onLanguage: (String) -> Unit, onVariant: (Variant) -> Unit, onNewPerDay: (Int) -> Unit,
    onAbout: () -> Unit, onBack: () -> Unit,
) {
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(bottom = 24.dp)) {
        IconButton(onBack, Modifier.padding(start = 8.dp, top = 8.dp)) { AppIcon(R.drawable.ic_back, stringResource(R.string.back)) }
        Column(Modifier.padding(horizontal = 16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            ScreenTitle(stringResource(R.string.settings), Modifier.padding(horizontal = 4.dp))
            Panel(padding = PaddingValues(top = 16.dp, bottom = 8.dp)) {
                Text(stringResource(R.string.app_language), Modifier.padding(start = 16.dp, end = 16.dp, bottom = 4.dp), style = MaterialTheme.typography.titleMedium)
                Column(Modifier.selectableGroup()) {
                    for ((code, name) in listOf("" to stringResource(R.string.language_system)) + LANGUAGES) Row(
                        Modifier.fillMaxWidth().selectable(language == code, role = Role.RadioButton) { onLanguage(code) }
                            .heightIn(min = 48.dp).padding(horizontal = 16.dp),
                        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(16.dp),
                    ) {
                        RadioButton(language == code, null)
                        Text(name, style = MaterialTheme.typography.bodyLarge)
                    }
                }
            }
            Panel {
                Text(stringResource(R.string.model_3d), style = MaterialTheme.typography.titleMedium)
                Spacer(Modifier.height(12.dp))
                Text(stringResource(R.string.sex), Modifier.padding(bottom = 4.dp), style = MaterialTheme.typography.labelLarge)
                SexPicker(variant.sex, { onVariant(variant.copy(sex = it)) }, Modifier.fillMaxWidth(), named = true)
                Spacer(Modifier.height(12.dp))
                Text(stringResource(R.string.quality), Modifier.padding(bottom = 4.dp), style = MaterialTheme.typography.labelLarge)
                QualityPicker(variant.quality, { onVariant(variant.copy(quality = it)) }, Modifier.fillMaxWidth())
            }
            Panel {
                Text(stringResource(R.string.tab_cards), style = MaterialTheme.typography.titleMedium)
                Spacer(Modifier.height(12.dp))
                Text(stringResource(R.string.new_per_day), Modifier.padding(bottom = 4.dp), style = MaterialTheme.typography.labelLarge)
                NewPerDayPicker(newPerDay, onNewPerDay)
            }
            TextButton(onAbout) { Text(stringResource(R.string.about_link)) }
        }
    }
}

@Composable
fun AboutScreen(onBack: () -> Unit) {
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(bottom = 24.dp)) {
        IconButton(onBack, Modifier.padding(start = 8.dp, top = 8.dp)) { AppIcon(R.drawable.ic_back, stringResource(R.string.back)) }
        Column(Modifier.padding(horizontal = 20.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            ScreenTitle(stringResource(R.string.about))
            Text(stringResource(R.string.about_intro))
            Text(stringResource(R.string.about_offline))
            Heading(stringResource(R.string.about_author_title))
            TextWithLinks(stringResource(R.string.about_author), "github.com/ArekDe")
            Heading(stringResource(R.string.about_content_title))
            Text(stringResource(R.string.about_content))
            Heading(stringResource(R.string.about_model_title))
            Text(stringResource(R.string.about_model))
            TextWithLinks(stringResource(R.string.about_female), "zenodo.org/records/10047292")
            TextWithLinks(stringResource(R.string.about_license), "z-anatomy.com", "creativecommons.org/licenses/by-sa/4.0")
            Heading(stringResource(R.string.tab_cards))
            Text(stringResource(R.string.about_cards))
            Heading(stringResource(R.string.about_source_title))
            TextWithLinks(stringResource(R.string.about_source), "github.com/ArekDe/anatoteka")
        }
    }
}

/** Pod tekstem stoją adresy, które otwierają się w przeglądarce telefonu. */
@Composable
private fun TextWithLinks(text: String, vararg addresses: String) {
    val style = TextLinkStyles(SpanStyle(color = MaterialTheme.colorScheme.primary, textDecoration = TextDecoration.Underline))
    Text(buildAnnotatedString {
        append(text)
        addresses.forEach { append('\n'); withLink(LinkAnnotation.Url("https://$it", style)) { append(it) } }
    })
}

@Composable
private fun Heading(t: String) = Text(t, Modifier.padding(top = 8.dp), style = MaterialTheme.typography.titleMedium)
