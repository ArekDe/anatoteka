package io.github.arekde.anatoteka

import android.content.Context
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.hasSetTextAction
import androidx.compose.ui.test.junit4.v2.createComposeRule
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onFirst
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.compose.ui.test.performTextInput
import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import io.github.arekde.anatoteka.data.AnatotekaDb
import io.github.arekde.anatoteka.srs.Fsrs
import io.github.arekde.anatoteka.three.Quality
import io.github.arekde.anatoteka.ui.AnatotekaRoot
import io.github.arekde.anatoteka.ui.AnatotekaTheme
import io.github.arekde.anatoteka.ui.BoneScreen
import io.github.arekde.anatoteka.ui.MuscleScreen
import io.github.arekde.anatoteka.ui.NerveScreen
import java.time.ZoneId
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode

/** Przechodzenie między stronami kości, mięśni i nerwów. */
@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [35], qualifiers = "pl-w411dp-h891dp-420dpi")
class NavigationTest {
    @get:Rule val rule = createComposeRule()

    @Test
    fun `z kosci do miesnia do nerwu i na model`() {
        val context = ApplicationProvider.getApplicationContext<Context>()
        val db = Room.inMemoryDatabaseBuilder(context, AnatotekaDb::class.java).allowMainThreadQueries().build()
        val vm = AppViewModel(testContent(), db.dao(), Settings(context), { 0L }, ZoneId.of("Europe/Warsaw"), Fsrs(fuzz = null))
        rule.setContent { AnatotekaTheme(false) { AnatotekaRoot(vm) {} } }

        rule.onNodeWithText("Kości").performClick()
        rule.onNode(hasSetTextAction()).performTextInput("lopatka")
        rule.onNodeWithText("Łopatka").performClick()
        rule.onNodeWithText("Najważniejsze elementy").assertIsDisplayed()
        rule.onAllNodesWithText("Naramienny").onFirst().performScrollTo().performClick()
        rule.onNodeWithText("Mięsień naramienny").assertIsDisplayed()
        rule.onNodeWithText("Nerw pachowy").performScrollTo().performClick()
        rule.onNodeWithText("Przebieg").assertIsDisplayed()
        rule.onNodeWithText("Pełny ekran").performClick()
        rule.onNodeWithText("Unerwiane mięśnie").assertIsDisplayed()
        rule.onNodeWithContentDescription("Wróć").performClick()
        repeat(3) { rule.onNodeWithContentDescription("Wróć").performScrollTo().performClick() }
        rule.onNodeWithText("Atlas kości").assertIsDisplayed()
    }

    @Test
    fun `kazda strona sie otwiera`() {
        val content = testContent()
        val titles = content.muscles.map { "miesien/${it.id}" to it.name } + content.bones.map { "kosc/${it.id}" to it.name } +
            content.nerveList.map { "nerw/${it.id}" to it.name }
        var route by mutableStateOf(titles.first().first)
        rule.setContent {
            AnatotekaTheme(false) {
                val id = route.substringAfter('/')
                when (route.substringBefore('/')) {
                    "miesien" -> MuscleScreen(content, content.muscle(id)!!, Quality.LOW, {}) {}
                    "kosc" -> BoneScreen(content, content.bone(id)!!, Quality.LOW, {}) {}
                    else -> NerveScreen(content, content.nerve(id)!!, Quality.LOW, {}) {}
                }
            }
        }
        for ((r, title) in titles) {
            route = r
            rule.waitForIdle()
            rule.onAllNodesWithText(title).onFirst().assertExists()
        }
    }
}
