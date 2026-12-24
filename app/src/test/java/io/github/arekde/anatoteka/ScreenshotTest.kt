package io.github.arekde.anatoteka

import android.content.Context
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalInspectionMode
import androidx.compose.ui.test.junit4.v2.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.onRoot
import androidx.compose.ui.test.performClick
import androidx.test.core.app.ApplicationProvider
import com.github.takahirom.roborazzi.captureRoboImage
import io.github.arekde.anatoteka.quiz.QuizGenerator
import io.github.arekde.anatoteka.srs.Fsrs
import io.github.arekde.anatoteka.srs.Rating
import io.github.arekde.anatoteka.srs.SrsCard
import io.github.arekde.anatoteka.study.CardKind
import io.github.arekde.anatoteka.study.DeckCounts
import io.github.arekde.anatoteka.study.Flashcard
import io.github.arekde.anatoteka.study.GroupScore
import io.github.arekde.anatoteka.three.PartKind
import io.github.arekde.anatoteka.three.Picked
import io.github.arekde.anatoteka.three.Quality
import io.github.arekde.anatoteka.three.Sex
import io.github.arekde.anatoteka.three.Variant
import io.github.arekde.anatoteka.ui.AboutScreen
import io.github.arekde.anatoteka.ui.AnatotekaTheme
import io.github.arekde.anatoteka.ui.AtlasScreen
import io.github.arekde.anatoteka.ui.BoneScreen
import io.github.arekde.anatoteka.ui.DecksScreen
import io.github.arekde.anatoteka.ui.JointScreen
import io.github.arekde.anatoteka.ui.Model3DScreen
import io.github.arekde.anatoteka.ui.MuscleScreen
import io.github.arekde.anatoteka.ui.NerveScreen
import io.github.arekde.anatoteka.ui.OrganScreen
import io.github.arekde.anatoteka.ui.ProgressScreen
import io.github.arekde.anatoteka.ui.QuizScreen
import io.github.arekde.anatoteka.ui.QuizSetupScreen
import io.github.arekde.anatoteka.ui.SettingsScreen
import io.github.arekde.anatoteka.ui.StudyScreen
import io.github.arekde.anatoteka.ui.Topic
import io.github.arekde.anatoteka.ui.VesselScreen
import io.github.arekde.anatoteka.ui.Viewer3DState
import kotlin.random.Random
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode

private const val PHONE = "w400dp-h890dp-420dpi"

@Config(sdk = [35], qualifiers = "pl-$PHONE") class ScreenshotTest : Screenshots("pl")
@Config(sdk = [35], qualifiers = "en-$PHONE") class ScreenshotEnglishTest : Screenshots("en")
@Config(sdk = [35], qualifiers = "es-$PHONE") class ScreenshotSpanishTest : Screenshots("es")
@Config(sdk = [35], qualifiers = "de-$PHONE") class ScreenshotGermanTest : Screenshots("de")
@Config(sdk = [35], qualifiers = "ru-$PHONE") class ScreenshotRussianTest : Screenshots("ru")
// Wąski telefon z powiększoną czcionką i językiem o długich słowach: tu najłatwiej coś się urwie.
@Config(sdk = [35], qualifiers = "de-w360dp-h740dp-xhdpi", fontScale = 1.3f) class ScreenshotNarrowTest : Screenshots("de", "waski")

/** Zrzuty ekranów do obejrzenia: ./gradlew recordRoborazziDebug, wynik w app/build/zrzuty. */
@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
abstract class Screenshots(private val language: String, private val folder: String = language) {
    @get:Rule val rule = createComposeRule()
    private val content = testContent(language)

    private fun shot(name: String, dark: Boolean = false, screen: @Composable () -> Unit) {
        rule.setContent {
            CompositionLocalProvider(LocalInspectionMode provides true) {
                AnatotekaTheme(dark) { Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) { screen() } }
            }
        }
        rule.onRoot().captureRoboImage("build/zrzuty/$folder/$name.png")
    }

    private fun text(id: Int) = ApplicationProvider.getApplicationContext<Context>().getString(id)

    private val dashboard = DashboardState(
        all = DeckCounts(18, 15, 61, 24, 244),
        groups = (content.regions + content.groups).associate { g -> g.id to if (g.id == "bark") DeckCounts(0, 0, 30, 12, 30) else DeckCounts(3, 5, 7, 2, 25) },
        streak = 4, reviewsToday = 22, weakest = listOf(GroupScore("przedramie_tyl", 6, 14), GroupScore("klab", 5, 9)), newPerDay = 15,
    )

    private fun study(id: String, kind: CardKind, revealed: Boolean) = StudyState(
        null, Flashcard(content.muscle(id)!!, kind), revealed,
        Rating.entries.associateWith { Fsrs(fuzz = null).review(SrsCard(), it, 0, null) }, 0, dashboard.all, 9,
    )

    @Test fun atlas() = shot("1_atlas") { AtlasScreen(content, {}) {} }
    @Test fun atlasCiemny() = shot("1_atlas_ciemny", dark = true) { AtlasScreen(content, {}) {} }
    @Test fun miesien() = shot("2_miesien") { MuscleScreen(content, content.muscle("dwuglowy_ramienia")!!, Variant(), {}, {}) {} }
    @Test fun miesienCiemny() = shot("2_miesien_ciemny", dark = true) { MuscleScreen(content, content.muscle("prostownik_promieniowy_dlugi_nadgarstka")!!, Variant(), {}, {}) {} }
    @Test fun model3d() = shot("2_model3d") { Model3DScreen(content, Topic.of(content, "miesien/naramienny")!!, Variant(), {}, {}) {} }
    @Test fun kosc() = shot("2_kosc") { BoneScreen(content, content.bone("lopatka")!!, Variant(), {}, {}) {} }
    @Test fun nerw() = shot("2_nerw_ciemny", dark = true) { NerveScreen(content, content.nerve("promieniowy")!!, Variant(), {}, {}) {} }
    private fun section(name: String, label: String, dark: Boolean = false) {
        rule.setContent {
            CompositionLocalProvider(LocalInspectionMode provides true) {
                AnatotekaTheme(dark) { Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) { AtlasScreen(content, {}) {} } }
            }
        }
        rule.onNodeWithText(label).performClick()
        rule.onRoot().captureRoboImage("build/zrzuty/$folder/$name.png")
    }
    @Test fun atlasKosci() = section("1_atlas_kosci", text(R.string.bones))
    @Test fun atlasOkolica() = section("1_atlas_dolna", content.regions.single { it.id == "dolna" }.name)
    @Test fun atlasNaczyn() = section("1_atlas_naczynia", text(R.string.vessels))
    @Test fun atlasNarzadow() = section("1_atlas_narzady_ciemny", text(R.string.organs), dark = true)
    @Test fun atlasStawow() = section("1_atlas_stawy", text(R.string.joints))
    @Test fun staw() = shot("2_staw") { JointScreen(content, content.joint("kolanowy")!!, Variant(), {}, {}) {} }
    @Test fun stawKregoslupa() = shot("2_staw_ciemny", dark = true) { JointScreen(content, content.joint("miedzykregowe")!!, Variant(), {}, {}) {} }
    @Test fun staw3d() = shot("2_staw3d") { Model3DScreen(content, Topic.of(content, Topic.joint("kolanowy"))!!, Variant(), {}, {}) {} }
    @Test fun stawy3d() {
        val topic = Topic.of(content, Topic.ALL_JOINTS)!!
        val state = Viewer3DState(topic.focus, topic.view, topic.options.copy(hidden = listOf("torebka_kolana")))
        state.picked = Picked(PartKind.JOINT, "torebka_biodrowa.l")
        shot("2_stawy3d_ciemny", dark = true) { Model3DScreen(content, topic, state, Variant(), {}, {}) {} }
    }
    @Test fun naczynie() = shot("2_naczynie") { VesselScreen(content, content.vessel("pachowa")!!, Variant(), {}, {}) {} }
    @Test fun narzad() = shot("2_narzad") { OrganScreen(content, content.organ("serce")!!, Variant(), {}, {}) {} }
    @Test fun narzady3d() = shot("2_narzady3d_ciemny", dark = true) { Model3DScreen(content, Topic.of(content, Topic.ALL_ORGANS)!!, Variant(), {}, {}) {} }
    @Test fun cialo3d() = shot("2_cialo3d") { Model3DScreen(content, Topic.of(content, Topic.ALL_MUSCLES)!!, Variant(), {}, {}) {} }
    @Test fun cialo3dUkryte() {
        val topic = Topic.of(content, Topic.ALL_MUSCLES)!!
        val state = Viewer3DState(topic.focus, topic.view, topic.options.copy(hidden = listOf("naramienny", "posladkowy_wielki", "czworoboczny")))
        state.picked = Picked(PartKind.BODY_MUSCLE, "krawiecki")
        shot("2_cialo3d_ukryte") { Model3DScreen(content, topic, state, Variant(), {}, {}) {} }
    }
    @Test fun miesienStopy() = shot("2_miesien_stopy") { MuscleScreen(content, content.muscle("przywodziciel_palucha")!!, Variant(), {}, {}) {} }
    @Test fun nerwNowy() = shot("2_nerw_przeponowy") { NerveScreen(content, content.nerve("przeponowy")!!, Variant(), {}, {}) {} }
    @Test fun atlasNerwow() = section("1_atlas_nerwy_ciemny", text(R.string.nerves), dark = true)
    @Test fun fiszki() = shot("3_fiszki") { DecksScreen(content, dashboard, {}, {}) {} }
    @Test fun fiszkaPytanie() = shot("4_fiszka_pytanie") { StudyScreen(content, study("podlopatkowy", CardKind.IMAGE, false), {}, {}, {}) }
    @Test fun fiszkaOdpowiedz() = shot("4_fiszka_odpowiedz") { StudyScreen(content, study("dwuglowy_ramienia", CardKind.ORIGIN, true), {}, {}, {}) }
    @Test fun fiszkaCiemna() = shot("4_fiszka_ciemna", dark = true) { StudyScreen(content, study("nadgrzebieniowy", CardKind.INSERTION, true), {}, {}, {}) }
    @Test fun quizStart() = shot("5_quiz_start") { QuizSetupScreen(content, {}) {} }

    private fun question(kind: CardKind, id: String) = QuizGenerator(content, Random(3)).question(content.muscle(id)!!, kind)!!

    @Test fun quizPytanie() = shot("6_quiz_rysunek") { QuizScreen(content, QuizState(listOf(question(CardKind.IMAGE, "zebaty_przedni"))), {}, {}, {}, {}) }
    @Test fun quizOdpowiedz() {
        val q = question(CardKind.ORIGIN, "zginacz_gleboki_palcow")
        shot("6_quiz_odpowiedz") { QuizScreen(content, QuizState(listOf(q), 0, (q.correct + 1) % 4, listOf(false)), {}, {}, {}, {}) }
    }
    @Test fun quizWynik() {
        val qs = QuizGenerator(content, Random(5)).generate(setOf("bark", "ramie"))
        shot("7_quiz_wynik") { QuizScreen(content, QuizState(qs, 10, null, List(10) { it % 4 != 0 }), {}, {}, {}, {}) }
    }
    @Test fun postepy() = shot("8_postepy") { ProgressScreen(content, dashboard) {} }
    @Test fun ustawienia() = shot("9_ustawienia") { SettingsScreen("", Variant(), 15, {}, {}, {}, {}) {} }
    @Test fun ustawieniaCiemne() = shot("9_ustawienia_ciemne", dark = true) { SettingsScreen(language, Variant(Quality.LOW, Sex.FEMALE), 30, {}, {}, {}, {}) {} }
    @Test fun oAplikacji() = shot("9_o_aplikacji") { AboutScreen {} }
}
