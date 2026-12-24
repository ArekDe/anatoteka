package io.github.arekde.anatoteka

import android.content.Context
import android.content.res.Configuration
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertIsSelected
import androidx.compose.ui.test.junit4.StateRestorationTester
import androidx.compose.ui.test.junit4.v2.createAndroidComposeRule
import androidx.compose.ui.test.junit4.v2.createComposeRule
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import io.github.arekde.anatoteka.data.AnatotekaDb
import io.github.arekde.anatoteka.data.Content
import io.github.arekde.anatoteka.quiz.QuizGenerator
import io.github.arekde.anatoteka.srs.Fsrs
import io.github.arekde.anatoteka.study.CardKind
import io.github.arekde.anatoteka.ui.AnatotekaRoot
import io.github.arekde.anatoteka.ui.AnatotekaTheme
import io.github.arekde.anatoteka.ui.intervalLabel
import java.io.File
import java.time.ZoneId
import java.util.Locale
import javax.xml.parsers.DocumentBuilderFactory
import kotlin.random.Random
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.annotation.Config
import org.w3c.dom.Element

private val codes = LANGUAGES.map { it.first }

/** Napisy i treść we wszystkich językach. */
class TranslationTest {
    private fun strings(code: String): Map<String, Element> {
        val dir = if (code == "en") "values" else "values-$code"
        val root = DocumentBuilderFactory.newInstance().newDocumentBuilder().parse(File("src/main/res/$dir/strings.xml")).documentElement
        return (0 until root.childNodes.length).map(root.childNodes::item).filterIsInstance<Element>().associateBy { it.getAttribute("name") }
    }

    private fun arguments(s: String) = Regex("""%(\d\$)?[.\d]*[a-z]""").findAll(s).map { it.value }.sorted().toList()

    @Test
    fun `kazdy napis jest w kazdym jezyku i ma te same luki`() {
        val english = strings("en") - "app_name"
        // Kategorie liczby mnogiej, których wymaga dany język.
        val quantities = mapOf("en" to "one other", "de" to "one other", "es" to "one many other", "pl" to "one few many other", "ru" to "one few many other")
        for (code in codes) {
            val own = strings(code) - "app_name"
            assertEquals(code, english.keys, own.keys)
            for ((name, element) in own) {
                val expected = arguments(english.getValue(name).textContent.substringBefore("\n\n"))
                if (element.tagName == "plurals") {
                    val items = element.getElementsByTagName("item").let { l -> (0 until l.length).map { l.item(it) as Element } }
                    assertEquals("$code $name", quantities.getValue(code).split(' '), items.map { it.getAttribute("quantity") })
                    items.forEach { assertEquals("$code $name", listOf("%d"), arguments(it.textContent)) }
                } else assertEquals("$code $name", expected, arguments(element.textContent))
            }
        }
        assertEquals(codes, codes.map { strings(it).getValue("language").textContent })
    }

    @Test
    fun `tresc w kazdym jezyku ma ten sam uklad`() {
        fun Content.outline() = listOf(
            muscles.map { m -> listOf(m.id, m.group, m.origin.map { it.part.isEmpty() }, m.insertion.map { it.part.isEmpty() }, m.notes.isEmpty(), m.imageNote.isEmpty(), m.functions, m.nerves, m.lat) },
            bones.map { b -> listOf(b.id, b.landmarks.size, b.joints.size, b.notes.isEmpty(), b.parts.map { it.id }, b.origins, b.insertions) },
            nerveList.map { n -> listOf(n.id, n.motor.size, n.sensory.isEmpty(), n.injury.isEmpty(), n.modelNote.isEmpty(), n.muscles) },
            vessels.map { v -> listOf(v.id, v.region, v.lat, v.branches.size, v.notes.isEmpty(), v.parts.map { it.id to it.lat }) },
            organs.map { o -> listOf(o.id, o.region, o.lat, o.only, o.structure.size, o.nerves.isEmpty(), o.notes.isEmpty(), o.parts.map { it.id to it.lat }) },
            joints.map { j -> listOf(j.id, j.region, j.lat, j.structure.size, j.nerves.isEmpty(), j.notes.isEmpty(), j.parts.map { it.id to it.lat }, j.bones, j.muscles, j.movements.map { it.function to it.range.isEmpty() }, j.view, j.bothSides, j.xray) },
            jointRegions.map { it.id }, groups.map { it.id }, regions.map { it.id }, vesselRegions.map { it.id }, organSystems.map { it.id }, boneRegions.map { it.id }, nerveRegions.map { it.id }, nerves.keys, functions.keys,
        )
        val polish = testContent("pl")
        for (code in codes) {
            val c = testContent(code)
            assertEquals(code, polish.outline(), c.outline())
            assertTrue(code, (c.muscles.map { it.name } + c.bones.map { it.name } + c.nerveList.map { it.name } + c.vessels.flatMap { v -> v.parts.map { it.name } + v.name } + c.organs.flatMap { o -> o.parts.map { it.name } + o.name } + c.joints.flatMap { j -> j.parts.map { it.name } + j.name }).none { it.isBlank() || it[0].isLowerCase() })
        }
        // Żadne polskie zdanie nie zostało nieprzetłumaczone.
        for (code in codes - "pl") {
            val text = File(assets, "tresc/$code.json").readText()
            assertFalse(code, Regex("[ąćęłńśźżĄĆĘŁŃŚŹŻ]").containsMatchIn(text))
        }
        assertFalse(Regex("\"(nazwa|opis|uwagi|przebieg)\": \"[A-Za-z ]+\"").containsMatchIn(File(assets, "tresc/ru.json").readText()))
    }

    @Test
    fun `quiz dziala w kazdym jezyku i nie zdradza odpowiedzi`() {
        for (code in codes) {
            val content = testContent(code)
            for (seed in 0 until 3) {
                val gen = QuizGenerator(content, Random(seed))
                for (m in content.muscles) for (kind in CardKind.entries) {
                    val q = gen.question(m, kind) ?: continue
                    assertEquals("$code ${m.id} $kind", 4, q.options.map { it.lowercase() }.toSet().size)
                    val parts = (m.origin + m.insertion).map { it.part }.filter { it.isNotEmpty() }
                    if (kind == CardKind.ORIGIN || kind == CardKind.INSERTION) assertFalse("$code ${m.id}", parts.any { "$it:" in q.options[q.correct] })
                }
            }
        }
    }

    @Test
    fun `szukanie w innych jezykach`() {
        fun ids(code: String, q: String) = testContent(code).search(q, null).map { it.id }
        assertEquals(listOf("naramienny"), ids("de", "deltamuskel"))
        assertTrue("czworoboczny" in ids("ru", "трапециевидная"))
        assertTrue("naramienny" in ids("es", "musculo deltoides"))
        assertTrue("obly_wiekszy" in ids("en", "teres major"))
        assertTrue("bez ß", testContent("de").searchBones("fussskelett", null).isEmpty())
        assertEquals("fuss", Content.normalize("Fuß"))
        assertEquals("подъем", Content.normalize("Подъём"))
    }
}

/** Zmiana języka w działającej aplikacji. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35], qualifiers = "pl-w411dp-h891dp-420dpi")
class LanguageSwitchTest {
    private val app get() = ApplicationProvider.getApplicationContext<AnatotekaApp>()

    private fun localized(code: String): Context =
        app.createConfigurationContext(Configuration(app.resources.configuration).apply { setLocale(Locale.forLanguageTag(code)) })

    @Test
    fun `liczby sa odmieniane po polsku i po rosyjsku`() {
        fun cards(code: String, vararg n: Int) = n.map { localized(code).resources.getQuantityString(R.plurals.cards_today, it, it) }
        assertEquals(listOf("1 fiszka na dziś", "3 fiszki na dziś", "5 fiszek na dziś", "12 fiszek na dziś", "22 fiszki na dziś"), cards("pl", 1, 3, 5, 12, 22))
        assertEquals(listOf("1 карточка на сегодня", "3 карточки на сегодня", "5 карточек на сегодня", "11 карточек на сегодня", "21 карточка на сегодня"), cards("ru", 1, 3, 5, 11, 21))
        assertEquals(listOf("1 Karte für heute", "5 Karten für heute"), cards("de", 1, 5))
        assertEquals(listOf("1 tarjeta para hoy", "5 tarjetas para hoy"), cards("es", 1, 5))
        assertEquals("1 card for today", cards("en", 1).single())
        assertEquals("nieznany język telefonu", "5 cards for today", cards("fr", 5).single())
    }

    @Test
    fun `od Androida 13 wybor pamieta system`() {
        val settings = Settings(app)
        assertEquals("", settings.language)
        settings.language = "ru"
        assertEquals("ru", app.getSystemService(android.app.LocaleManager::class.java).applicationLocales.toLanguageTags())
        assertEquals("ru", Settings(app).language)
        settings.language = ""
        assertEquals("", settings.language)
        assertTrue(app.inChosenLanguage() === app)
    }
}

/** Android 8–12: język pamięta sama aplikacja. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [30], qualifiers = "pl-w411dp-h891dp-420dpi")
class LanguageOnOlderAndroidTest {
    @get:Rule val rule = createAndroidComposeRule<MainActivity>()

    @Test
    fun `zmiana jezyka zostawia na tym samym ekranie`() {
        rule.onNodeWithText("Atlas mięśni").assertIsDisplayed()
        rule.onNodeWithContentDescription("Ustawienia").performClick()
        rule.onNodeWithText("Jak w telefonie").assertIsSelected()
        for ((code, title, back) in listOf(Triple("Deutsch", "Einstellungen", "Zurück"), Triple("Русский", "Настройки", "Назад"), Triple("Español", "Ajustes", "Volver"), Triple("English", "Settings", "Back"))) {
            rule.onNodeWithText(code).performClick()
            rule.waitForIdle()
            rule.onNodeWithText(title).assertIsDisplayed()
            rule.onNodeWithText(code).assertIsSelected()
            rule.onNodeWithContentDescription(back).assertIsDisplayed()
        }
        rule.onNodeWithContentDescription("Back").performClick()
        rule.onNodeWithText("Muscle atlas").assertIsDisplayed()
        rule.onNodeWithText("Trapezius").assertExists()

        rule.onNodeWithContentDescription("Settings").performClick()
        rule.onNodeWithText("Same as phone").performScrollTo().performClick()
        rule.waitForIdle()
        rule.onNodeWithText("Ustawienia").assertExists()
    }
}

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [26, 32], qualifiers = "pl-w411dp-h891dp-420dpi")
class ChosenLanguageContextTest {
    @Test
    fun `wybrany jezyk nie zmienia reszty ustawien telefonu`() {
        val app = ApplicationProvider.getApplicationContext<AnatotekaApp>()
        assertTrue(app.inChosenLanguage() === app)
        Settings(app).language = "de"
        RuntimeEnvironment.setQualifiers("+land-night")
        RuntimeEnvironment.setFontScale(1.5f)
        val context = app.inChosenLanguage()
        assertEquals("Einstellungen", context.getString(R.string.settings))
        assertEquals("1,5 Jahre", context.getString(R.string.years, 1.5f))
        val c = context.resources.configuration
        assertEquals(Configuration.ORIENTATION_LANDSCAPE, c.orientation)
        assertEquals(Configuration.UI_MODE_NIGHT_YES, c.uiMode and Configuration.UI_MODE_NIGHT_MASK)
        assertEquals(1.5f, c.fontScale, 0f)
    }
}

/** Powrót do aplikacji, którą system w międzyczasie zamknął. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35], qualifiers = "pl-w411dp-h891dp-420dpi")
class RestoreTest {
    @get:Rule val rule = createComposeRule()

    private fun model(): AppViewModel {
        val context = ApplicationProvider.getApplicationContext<Context>()
        val db = Room.inMemoryDatabaseBuilder(context, AnatotekaDb::class.java).allowMainThreadQueries().build()
        return AppViewModel(testContent(), db.dao(), Settings(context), { 0L }, ZoneId.of("Europe/Warsaw"), Fsrs(fuzz = null))
    }

    @Test
    fun `przerwany quiz i nauka wracaja do wyboru`() {
        var vm by mutableStateOf(model())
        val tester = StateRestorationTester(rule)
        tester.setContent { AnatotekaTheme(false) { AnatotekaRoot(vm) {} } }
        rule.onNodeWithText("Quiz").performClick()
        rule.onNodeWithText("Zacznij quiz").performScrollTo().performClick()
        rule.onNodeWithContentDescription("Zakończ quiz").assertIsDisplayed()
        vm = model()
        tester.emulateSavedInstanceStateRestore()
        rule.onNodeWithText("Z czego pytać?").assertIsDisplayed()

        rule.onNodeWithText("Fiszki").performClick()
        rule.waitUntil(5_000) { rule.onAllNodesWithText("Zacznij naukę").fetchSemanticsNodes().isNotEmpty() }
        rule.onNodeWithText("Zacznij naukę").performClick()
        rule.onNodeWithContentDescription("Zakończ naukę").assertIsDisplayed()
        vm = model()
        tester.emulateSavedInstanceStateRestore()
        rule.waitUntil(5_000) { rule.onAllNodesWithText("Nowe fiszki dziennie").fetchSemanticsNodes().isNotEmpty() }
    }

    @Test
    fun `odstepy powtorek`() {
        val spans = listOf(60_000L, 600_000, 5 * 3_600_000, Fsrs.DAY, 8 * Fsrs.DAY, 61 * Fsrs.DAY, 200 * Fsrs.DAY, 550 * Fsrs.DAY)
        var labels = emptyList<String>()
        rule.setContent { labels = spans.map { intervalLabel(it) } }
        rule.runOnIdle { assertEquals(listOf("1 min", "10 min", "5 godz.", "1 dzień", "8 dni", "2 miesiące", "6 miesięcy", "1,5 roku"), labels) }
    }
}
