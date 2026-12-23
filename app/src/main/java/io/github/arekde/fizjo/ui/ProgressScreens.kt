package io.github.arekde.fizjo.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import io.github.arekde.fizjo.DashboardState
import io.github.arekde.fizjo.R
import io.github.arekde.fizjo.data.Content

@Composable
fun ProgressScreen(content: Content, s: DashboardState?, onAbout: () -> Unit) {
    Column(
        Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        ScreenTitle("Postępy", Modifier.padding(start = 4.dp))
        if (s == null) return@Column
        Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Panel(Modifier.weight(1f)) {
                Text(plural(s.streak, "dzień", "dni", "dni"), style = MaterialTheme.typography.headlineSmall)
                Text("nauki z rzędu", color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            Panel(Modifier.weight(1f)) {
                Text(plural(s.reviewsToday, "ocena", "oceny", "ocen"), style = MaterialTheme.typography.headlineSmall)
                Text("fiszek dzisiaj", color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
        Panel {
            Text("Fiszki", style = MaterialTheme.typography.titleMedium)
            Spacer(Modifier.height(8.dp))
            Bar("Poznane", s.all.seen, s.all.total)
            Spacer(Modifier.height(12.dp))
            Bar("Utrwalone", s.all.mastered, s.all.total)
            Text(
                "Utrwalona fiszka to taka, którą pamiętasz przez co najmniej 3 tygodnie.", Modifier.padding(top = 8.dp),
                style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        Panel {
            Text("Najsłabsze działy", style = MaterialTheme.typography.titleMedium)
            Spacer(Modifier.height(8.dp))
            if (s.weakest.isEmpty()) Text(
                "Pojawią się tu, gdy odpowiesz na co najmniej 5 pytań z jednego działu.", color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            s.weakest.take(3).forEach {
                Row(Modifier.fillMaxWidth().padding(vertical = 4.dp)) {
                    Text(content.groupName(it.group), Modifier.weight(1f))
                    Text("${it.percent}% dobrze", style = MaterialTheme.typography.labelLarge)
                }
            }
        }
        TextButton(onAbout) { Text("O aplikacji, autorzy i licencje") }
    }
}

@Composable
private fun Bar(label: String, n: Int, total: Int) {
    Row(Modifier.fillMaxWidth().padding(bottom = 6.dp)) {
        Text(label, Modifier.weight(1f))
        Text("$n z $total", style = MaterialTheme.typography.labelLarge)
    }
    LinearProgressIndicator({ n.toFloat() / total }, Modifier.fillMaxWidth(), trackColor = MaterialTheme.colorScheme.surfaceVariant, drawStopIndicator = {})
}

@Composable
fun AboutScreen(onBack: () -> Unit) {
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(bottom = 24.dp)) {
        IconButton(onBack, Modifier.padding(start = 8.dp, top = 8.dp)) { AppIcon(R.drawable.ic_back, "Wróć") }
        Column(Modifier.padding(horizontal = 20.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            ScreenTitle("O aplikacji")
            Text("Fizjo pomaga studentom fizjoterapii uczyć się mięśni kończyny górnej. Działa bez internetu i niczego nie wysyła z telefonu.")
            Heading("Zanim zaufasz treści")
            Text("Opisy to wersja robocza i nie sprawdził ich jeszcze specjalista. Przed egzaminem porównaj je z podręcznikiem. Aplikacja nie służy do diagnozowania ani leczenia.")
            Heading("Rysunki")
            Text("Rysunki powstały z modelu 3D Z-Anatomy (Gauthier Kervyn i współautorzy), opartego na BodyParts3D, © The Database Center for Life Science (CC BY 4.0). Zmiany: wybór struktur, kolory, oświetlenie i poprawione oznaczenia przyczepów.")
            Text("Model i rysunki są na licencji CC BY-SA 4.0. Możesz je kopiować i zmieniać, jeśli podasz autorów i zachowasz tę samą licencję:\nz-anatomy.com\ncreativecommons.org/licenses/by-sa/4.0")
            Heading("Powtórki")
            Text("Terminy powtórek wylicza algorytm FSRS-6 na podstawie py-fsrs, © Open Spaced Repetition (licencja MIT).")
            Heading("Kod")
            Text("Kod źródłowy jest otwarty, na licencji GPL-3.0.")
        }
    }
}

@Composable
private fun Heading(t: String) = Text(t, Modifier.padding(top = 8.dp), style = MaterialTheme.typography.titleMedium)
