package io.github.arekde.anatoteka.ui

import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.util.LruCache
import androidx.annotation.DrawableRes
import androidx.annotation.PluralsRes
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.produceState
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalInspectionMode
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.pluralStringResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import io.github.arekde.anatoteka.R
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

private val cache = object : LruCache<String, Bitmap>(48 * 1024) {
    override fun sizeOf(key: String, value: Bitmap) = value.allocationByteCount / 1024
}

/** Rysunek z katalogu assets, dekodowany poza głównym wątkiem. */
@Composable
fun AssetImage(path: String, description: String?, modifier: Modifier = Modifier, scale: ContentScale = ContentScale.Fit) {
    val assets = LocalContext.current.assets
    fun decode() = assets.open(path).use { BitmapFactory.decodeStream(it) }?.also { cache.put(path, it) }
    val initial = cache.get(path) ?: if (LocalInspectionMode.current) decode() else null
    val bitmap by produceState(initial, path) {
        value = cache.get(path) ?: withContext(Dispatchers.IO) { decode() }
    }
    Box(modifier) {
        bitmap?.let { Image(it.asImageBitmap(), description, Modifier.matchParentSize(), contentScale = scale) }
    }
}

/** Rysunek w ramce o jego własnych proporcjach, żeby kości nie urywały się w połowie ramki. */
@Composable
fun Plate(path: String, description: String?, height: Dp, modifier: Modifier = Modifier) {
    Box(modifier.fillMaxWidth(), contentAlignment = Alignment.Center) {
        AssetImage(
            path, description,
            Modifier.height(height).aspectRatio(0.8f, matchHeightConstraintsFirst = true)
                .clip(RoundedCornerShape(20.dp)).background(LocalAnatomy.current.plate),
        )
    }
}

@Composable
fun AppIcon(@DrawableRes id: Int, description: String?, modifier: Modifier = Modifier) =
    Icon(painterResource(id), description, modifier)

@Composable
fun ScreenTitle(text: String, modifier: Modifier = Modifier) =
    Text(text, modifier.semantics { heading() }, style = MaterialTheme.typography.headlineMedium)

/** Tytuł głównego ekranu i ustawienia, zawsze w tym samym rogu. */
@Composable
fun MainTitle(text: String, onSettings: () -> Unit, modifier: Modifier = Modifier) {
    Row(modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
        ScreenTitle(text, Modifier.weight(1f))
        IconButton(onSettings) { AppIcon(R.drawable.ic_settings, stringResource(R.string.settings)) }
    }
}

@Composable
fun Panel(modifier: Modifier = Modifier, padding: PaddingValues = PaddingValues(16.dp), content: @Composable ColumnScope.() -> Unit) {
    Surface(modifier.fillMaxWidth(), shape = RoundedCornerShape(16.dp), color = MaterialTheme.colorScheme.surfaceContainerLow) {
        Column(Modifier.padding(padding), content = content)
    }
}

/** Liczba z odmienionym słowem: 1 fiszka, 2 fiszki, 5 fiszek. */
@Composable
fun plural(@PluralsRes id: Int, n: Int): String = pluralStringResource(id, n, n)

@Composable
fun intervalLabel(ms: Long): String {
    val min = (ms / 60_000).toInt()
    val days = (ms / 86_400_000).toInt()
    return when {
        min < 60 -> stringResource(R.string.minutes, maxOf(1, min))
        days < 1 -> stringResource(R.string.hours, min / 60)
        days < 31 -> plural(R.plurals.days, days)
        days < 365 -> plural(R.plurals.months, days / 30)
        else -> stringResource(R.string.years, days / 365f)
    }
}
