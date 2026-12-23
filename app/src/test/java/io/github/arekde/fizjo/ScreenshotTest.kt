package io.github.arekde.fizjo

import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalInspectionMode
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onRoot
import com.github.takahirom.roborazzi.captureRoboImage
import io.github.arekde.fizjo.quiz.QuizGenerator
import io.github.arekde.fizjo.srs.Fsrs
import io.github.arekde.fizjo.srs.Rating
import io.github.arekde.fizjo.srs.SrsCard
import io.github.arekde.fizjo.study.CardKind
import io.github.arekde.fizjo.study.DeckCounts
import io.github.arekde.fizjo.study.Flashcard
import io.github.arekde.fizjo.study.GroupScore
import io.github.arekde.fizjo.ui.AboutScreen
import io.github.arekde.fizjo.ui.AtlasScreen
import io.github.arekde.fizjo.ui.DecksScreen
import io.github.arekde.fizjo.ui.FizjoTheme
import io.github.arekde.fizjo.ui.MuscleScreen
import io.github.arekde.fizjo.ui.ProgressScreen
import io.github.arekde.fizjo.ui.QuizScreen
import io.github.arekde.fizjo.ui.QuizSetupScreen
import io.github.arekde.fizjo.ui.StudyScreen
import kotlin.random.Random
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode

/** Zrzuty ekranów do obejrzenia: ./gradlew recordRoborazziDebug, wynik w app/build/zrzuty. */
@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [35], qualifiers = "w400dp-h890dp-420dpi")
class ScreenshotTest {
    @get:Rule val rule = createComposeRule()
    private val content = testContent()

    private fun shot(name: String, dark: Boolean = false, screen: @Composable () -> Unit) {
        rule.setContent {
            CompositionLocalProvider(LocalInspectionMode provides true) {
                FizjoTheme(dark) { Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) { screen() } }
            }
        }
        rule.onRoot().captureRoboImage("build/zrzuty/$name.png")
    }

    private val dashboard = DashboardState(
        all = DeckCounts(18, 15, 61, 24, 244),
        groups = content.groups.associate { g -> g.id to if (g.id == "bark") DeckCounts(0, 0, 30, 12, 30) else DeckCounts(3, 5, 7, 2, 25) },
        streak = 4, reviewsToday = 22, weakest = listOf(GroupScore("przedramie_tyl", 6, 14), GroupScore("klab", 5, 9)), newPerDay = 15,
    )

    private fun study(id: String, kind: CardKind, revealed: Boolean) = StudyState(
        null, Flashcard(content.muscle(id)!!, kind), revealed,
        Rating.entries.associateWith { Fsrs(fuzz = null).review(SrsCard(), it, 0, null) }, 0, dashboard.all, 9,
    )

    @Test fun atlas() = shot("1_atlas") { AtlasScreen(content) {} }
    @Test fun atlasCiemny() = shot("1_atlas_ciemny", dark = true) { AtlasScreen(content) {} }
    @Test fun miesien() = shot("2_miesien") { MuscleScreen(content, content.muscle("dwuglowy_ramienia")!!) {} }
    @Test fun miesienCiemny() = shot("2_miesien_ciemny", dark = true) { MuscleScreen(content, content.muscle("prostownik_promieniowy_dlugi_nadgarstka")!!) {} }
    @Test fun fiszki() = shot("3_fiszki") { DecksScreen(content, dashboard, {}) {} }
    @Test fun fiszkaPytanie() = shot("4_fiszka_pytanie") { StudyScreen(content, study("podlopatkowy", CardKind.IMAGE, false), {}, {}, {}) }
    @Test fun fiszkaOdpowiedz() = shot("4_fiszka_odpowiedz") { StudyScreen(content, study("dwuglowy_ramienia", CardKind.ORIGIN, true), {}, {}, {}) }
    @Test fun fiszkaCiemna() = shot("4_fiszka_ciemna", dark = true) { StudyScreen(content, study("nadgrzebieniowy", CardKind.INSERTION, true), {}, {}, {}) }
    @Test fun quizStart() = shot("5_quiz_start") { QuizSetupScreen(content) {} }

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
    @Test fun oAplikacji() = shot("9_o_aplikacji") { AboutScreen {} }
}
