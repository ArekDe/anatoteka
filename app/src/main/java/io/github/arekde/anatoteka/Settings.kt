package io.github.arekde.anatoteka

import android.app.ActivityManager
import android.app.LocaleManager
import android.content.Context
import android.content.res.Configuration
import android.os.Build
import android.os.LocaleList
import io.github.arekde.anatoteka.three.Quality
import io.github.arekde.anatoteka.three.Sex
import io.github.arekde.anatoteka.three.Variant
import java.util.Locale

/** Języki aplikacji: kod i nazwa w tym właśnie języku. */
val LANGUAGES = listOf("de" to "Deutsch", "en" to "English", "es" to "Español", "pl" to "Polski", "ru" to "Русский")

class Settings(private val context: Context) {
    private val prefs = context.getSharedPreferences("ustawienia", Context.MODE_PRIVATE)
    var newPerDay: Int
        get() = prefs.getInt("nowe_dziennie", 15)
        set(value) = prefs.edit().putInt("nowe_dziennie", value).apply()

    private val lowRam = context.getSystemService(ActivityManager::class.java).isLowRamDevice
    var variant: Variant
        get() = Variant(
            prefs.getString("jakosc_3d", null)?.let { saved -> Quality.entries.find { it.name == saved } } ?: if (lowRam) Quality.LOW else Quality.HIGH,
            prefs.getString("plec_modelu", null)?.let { saved -> Sex.entries.find { it.name == saved } } ?: Sex.MALE,
        )
        set(value) = prefs.edit().putString("jakosc_3d", value.quality.name).putString("plec_modelu", value.sex.name).apply()

    /**
     * Kod języka albo pusty tekst, gdy ma być ten sam co w telefonie. Od Androida 13 pamięta go system,
     * więc ten sam wybór widać w ustawieniach telefonu.
     */
    var language: String
        get() = if (Build.VERSION.SDK_INT >= 33) {
            context.getSystemService(LocaleManager::class.java).applicationLocales.let { if (it.isEmpty) "" else it[0].language }
        } else prefs.getString("jezyk", null).orEmpty()
        set(value) {
            if (Build.VERSION.SDK_INT >= 33) {
                context.getSystemService(LocaleManager::class.java).applicationLocales = LocaleList.forLanguageTags(value)
            } else prefs.edit().putString("jezyk", value).apply()
        }
}

/** Przed Androidem 13 wybrany język trzeba podać ekranowi samemu, zanim się otworzy. */
fun Context.inChosenLanguage(): Context {
    val code = if (Build.VERSION.SDK_INT >= 33) "" else Settings(this).language
    if (code.isEmpty()) return this
    // Tylko język: reszta (obrót, wielkość liter) ma dalej przychodzić z telefonu.
    return createConfigurationContext(Configuration().apply { fontScale = 0f; setLocale(Locale.forLanguageTag(code)) })
}
