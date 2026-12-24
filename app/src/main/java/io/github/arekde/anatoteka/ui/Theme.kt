package io.github.arekde.anatoteka.ui

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Typography
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.Immutable
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp

/** Kolory przyczepów są te same na rysunkach i w tekście: czerwony = początkowy, niebieski = końcowy. */
@Immutable
data class AnatomyColors(val origin: Color, val insertion: Color, val plate: Color, val good: Color, val bad: Color)

val LocalAnatomy = staticCompositionLocalOf<AnatomyColors> { error("brak motywu") }

private val Light = lightColorScheme(
    primary = Color(0xFF1C5563), onPrimary = Color.White,
    primaryContainer = Color(0xFFD3E6EA), onPrimaryContainer = Color(0xFF0E3540),
    secondaryContainer = Color(0xFFD3E6EA), onSecondaryContainer = Color(0xFF0E3540),
    background = Color(0xFFF4F6F7), onBackground = Color(0xFF14262D),
    surface = Color(0xFFF4F6F7), onSurface = Color(0xFF14262D),
    surfaceVariant = Color(0xFFE3E9EB), onSurfaceVariant = Color(0xFF50636A),
    surfaceContainerLowest = Color.White, surfaceContainerLow = Color.White, surfaceContainer = Color(0xFFFBFCFC),
    surfaceContainerHigh = Color(0xFFEBF0F1), surfaceContainerHighest = Color(0xFFE3E9EB),
    outline = Color(0xFF7C8E95), outlineVariant = Color(0xFFD0D9DC),
)
private val Dark = darkColorScheme(
    primary = Color(0xFF8CCBD8), onPrimary = Color(0xFF06303A),
    primaryContainer = Color(0xFF1E4651), onPrimaryContainer = Color(0xFFCDEBF1),
    secondaryContainer = Color(0xFF1E4651), onSecondaryContainer = Color(0xFFCDEBF1),
    background = Color(0xFF0F1518), onBackground = Color(0xFFE3EAEC),
    surface = Color(0xFF0F1518), onSurface = Color(0xFFE3EAEC),
    surfaceVariant = Color(0xFF263338), onSurfaceVariant = Color(0xFFA5B6BC),
    surfaceContainerLowest = Color(0xFF0B1013), surfaceContainerLow = Color(0xFF182125), surfaceContainer = Color(0xFF141C20),
    surfaceContainerHigh = Color(0xFF202B30), surfaceContainerHighest = Color(0xFF263338),
    outline = Color(0xFF7F9299), outlineVariant = Color(0xFF334248),
)
private val LightAnatomy = AnatomyColors(Color(0xFFB82A22), Color(0xFF2450C8), Color.White, Color(0xFF1D7A4C), Color(0xFFB82A22))
private val DarkAnatomy = AnatomyColors(Color(0xFFFF8F84), Color(0xFF9DB6FF), Color(0xFF1B2529), Color(0xFF79D3A2), Color(0xFFFF8F84))

private val base = Typography()
private val Type = Typography(
    headlineMedium = base.headlineMedium.copy(fontWeight = FontWeight.Bold, fontSize = 28.sp, letterSpacing = (-0.4).sp),
    headlineSmall = base.headlineSmall.copy(fontWeight = FontWeight.Bold, letterSpacing = (-0.2).sp),
    titleLarge = base.titleLarge.copy(fontWeight = FontWeight.SemiBold),
    titleMedium = base.titleMedium.copy(fontWeight = FontWeight.SemiBold),
)

/** Nazwy łacińskie zawsze kursywą szeryfową, jak w atlasach. */
val LatinStyle = TextStyle(fontFamily = FontFamily.Serif, fontStyle = FontStyle.Italic, fontSize = 15.sp, lineHeight = 20.sp)

/** W quizie i na fiszkach tekst jest większy niż na stronach atlasu. */
val LatinLargeStyle = LatinStyle.copy(fontSize = 18.sp, lineHeight = 24.sp)
val AnswerStyle = TextStyle(fontSize = 18.sp, lineHeight = 26.sp)

@Composable
fun AnatotekaTheme(dark: Boolean = isSystemInDarkTheme(), content: @Composable () -> Unit) {
    CompositionLocalProvider(LocalAnatomy provides if (dark) DarkAnatomy else LightAnatomy) {
        MaterialTheme(colorScheme = if (dark) Dark else Light, typography = Type, content = content)
    }
}
