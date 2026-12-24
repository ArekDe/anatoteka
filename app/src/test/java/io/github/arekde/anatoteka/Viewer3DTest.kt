package io.github.arekde.anatoteka

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertIsSelected
import androidx.compose.ui.test.click
import androidx.compose.ui.test.doubleClick
import androidx.compose.ui.test.junit4.StateRestorationTester
import androidx.compose.ui.test.junit4.v2.createComposeRule
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performTouchInput
import androidx.compose.ui.test.pinch
import androidx.compose.ui.test.swipe
import io.github.arekde.anatoteka.three.Camera
import io.github.arekde.anatoteka.three.Focus
import io.github.arekde.anatoteka.three.Model3D
import io.github.arekde.anatoteka.three.Options
import io.github.arekde.anatoteka.three.PartKind
import io.github.arekde.anatoteka.three.Picked
import io.github.arekde.anatoteka.three.Quality
import io.github.arekde.anatoteka.three.Sex
import io.github.arekde.anatoteka.three.Variant
import io.github.arekde.anatoteka.ui.AnatotekaTheme
import io.github.arekde.anatoteka.ui.InlineViewer3D
import io.github.arekde.anatoteka.ui.Model3DScreen
import io.github.arekde.anatoteka.ui.Topic
import io.github.arekde.anatoteka.ui.Viewer3DState
import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertNotSame
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

/** Gesty i przyciski podglądu 3D. Samo rysowanie sprawdzają testy na telefonie (androidTest). */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35], qualifiers = "pl-w400dp-h890dp-420dpi")
class Viewer3DTest {
    @get:Rule val rule = createComposeRule()
    private val content = testContent()
    private val muscle = content.muscle("naramienny")!!
    private val topic = Topic.of(content, Topic.muscle(muscle.id))!!
    private val state = Viewer3DState(Focus.Muscle(muscle.id, muscle.nerves), "bok")
    private var variant by mutableStateOf(Variant(Quality.LOW))
    private var opened: String? = null
    private val camera get() = rule.runOnIdle { state.camera!! }

    private fun open() {
        rule.setContent { AnatotekaTheme(false) { Model3DScreen(content, topic, state, variant, { variant = it }, { opened = it }, {}) } }
        ready()
    }

    private fun ready() = rule.waitUntil(20_000) { state.camera != null }
    private fun surface() = rule.onNodeWithContentDescription("model 3D", substring = true)
    private fun same(a: Camera, b: Camera) = listOf(a.yaw - b.yaw, a.pitch - b.pitch, a.distance - b.distance, a.x - b.x, a.y - b.y, a.z - b.z).all { it in -1e-3f..1e-3f }

    @Test
    fun `jeden palec obraca i nie liczy sie jako stukniecie`() {
        open()
        val before = camera
        surface().performTouchInput { swipe(center, center + Offset(250f, 80f), 200) }
        rule.mainClock.advanceTimeBy(1_000)
        assertNotEquals(before.yaw, camera.yaw)
        assertNotEquals(before.pitch, camera.pitch)
        assertEquals(before.distance, camera.distance, 0f)
        assertNull("obrót nie wybiera mięśnia", state.picked)
    }

    @Test
    fun `dwa palce przyblizaja a podwojne stukniecie przywraca`() {
        open()
        val before = camera
        surface().performTouchInput { pinch(center - Offset(60f, 0f), center - Offset(240f, 0f), center + Offset(60f, 0f), center + Offset(240f, 0f), 300) }
        rule.mainClock.advanceTimeBy(1_000)
        assertTrue(camera.distance < before.distance * 0.7f)
        assertNull(state.picked)
        surface().performTouchInput { doubleClick(center) }
        rule.mainClock.advanceTimeBy(1_000)
        assertTrue(same(before, camera))
    }

    @Test
    fun `stukniecie nazywa miesien i pozwala go otworzyc`() {
        open()
        surface().performTouchInput { click(center) }
        rule.mainClock.advanceTimeBy(1_000)
        rule.runOnIdle { assertEquals(Picked(PartKind.MUSCLE, "naramienny"), state.picked) }
        rule.onNodeWithText("Pokaż").assertDoesNotExist()

        rule.onNodeWithText("Sąsiednie mięśnie").performClick()
        rule.runOnIdle { assertNull(state.picked) }
        // Poniżej mięśnia naramiennego, z tyłu ramienia, leży już inny mięsień.
        surface().performTouchInput { click(Offset(width * 0.4f, height * 0.9f)) }
        rule.mainClock.advanceTimeBy(1_000)
        val other = rule.runOnIdle { state.picked!! }
        assertEquals(PartKind.MUSCLE, other.kind)
        assertNotEquals("naramienny", other.id)
        rule.onNodeWithText("Pokaż").assertIsDisplayed().performClick()
        assertEquals("miesien/${other.id}", opened)
    }

    @Test
    fun `ujecia przyczepy i zmiana jakosci`() {
        open()
        rule.onNodeWithText("Tył").performClick()
        rule.mainClock.advanceTimeBy(1_000)
        assertEquals(180f, camera.yaw, 1e-2f)

        rule.onNodeWithText("Przyczepy").performClick()
        rule.onNodeWithText("początkowy").assertIsDisplayed()
        val before = camera
        val low = state.model!!
        rule.onNodeWithText("Wysoka").performClick()
        rule.waitForIdle()
        rule.waitUntil(20_000) { state.model !== low }
        assertTrue("wysoka jakość ma więcej szczegółów", state.model!!.indices.capacity() > low.indices.capacity())
        assertTrue("zmiana jakości nie rusza widoku", same(before, camera))
        assertTrue(state.options.attachments)
        rule.onNodeWithText("Nerw").performClick()
        rule.runOnIdle { assertTrue(state.layers!!.solid.any { it.part.id == "pachowy" }) }
        assertFalse(state.failed)
    }

    private val body = Topic.of(content, Topic.ALL_MUSCLES)!!

    @Test
    fun `cofnij przywraca ukryte miesnie po kolei`() {
        val whole = Viewer3DState(body.focus, body.view, body.options)
        rule.setContent { AnatotekaTheme(false) { Model3DScreen(content, body, whole, variant, { variant = it }, {}, {}) } }
        rule.waitUntil(20_000) { whole.camera != null }
        rule.onNodeWithText("Cofnij").assertDoesNotExist()

        // Dotykanie uda, brzucha, ramienia i podudzia, aż zniknie pięć mięśni.
        for (y in listOf(0.6f, 0.4f, 0.3f, 0.75f)) for (x in listOf(0.45f, 0.55f)) repeat(2) {
            if (whole.options.hidden.size == 5) return@repeat
            surface().performTouchInput { click(Offset(width * x, height * y)) }
            rule.mainClock.advanceTimeBy(1_000)
            if (rule.onAllNodesWithText("Ukryj").fetchSemanticsNodes().isNotEmpty()) rule.onNodeWithText("Ukryj").performClick()
        }
        val hidden = rule.runOnIdle { whole.options.hidden }
        assertEquals(5, hidden.toSet().size)
        for (left in 4 downTo 0) {
            rule.onNodeWithText("Cofnij").assertIsDisplayed().performClick()
            rule.runOnIdle { assertEquals("wraca ostatnio ukryty", hidden.take(left), whole.options.hidden) }
        }
        rule.onNodeWithText("Cofnij").assertDoesNotExist()
        rule.runOnIdle { assertEquals(body.options, whole.options) }

        rule.runOnIdle { hidden.forEach(whole::hide) }
        rule.onNodeWithText("Przywróć wszystkie (5)").assertIsDisplayed().performClick()
        rule.runOnIdle { assertEquals(body.options, whole.options) }
    }

    @Test
    fun `narzad mozna ukryc i przywrocic`() {
        val inside = Topic.of(content, Topic.ALL_ORGANS)!!
        val whole = Viewer3DState(inside.focus, inside.view, inside.options)
        rule.setContent { AnatotekaTheme(false) { Model3DScreen(content, inside, whole, variant, { variant = it }, { opened = it }, {}) } }
        rule.waitUntil(20_000) { whole.camera != null }
        surface().performTouchInput { click(Offset(width * .47f, height * .33f)) }
        rule.mainClock.advanceTimeBy(1_000)
        val organ = rule.runOnIdle { whole.picked!! }
        assertEquals(PartKind.ORGAN, organ.kind)
        rule.onNodeWithText("Ukryj").performClick()
        rule.runOnIdle { assertTrue(whole.layers!!.let { l -> l.solid + l.ghosts }.none { it.part.kind == PartKind.ORGAN && it.part.id == organ.id }) }
        rule.onNodeWithText("Cofnij").performClick()
        rule.runOnIdle { assertEquals(inside.options, whole.options) }
        // Ukrywanie i warstwy przetrwają obrót telefonu.
        rule.runOnIdle { whole.hide(organ.id); whole.options = whole.options.copy(vessels = true) }
        val saver = Viewer3DState.saver(inside)
        val saved = with(saver) { androidx.compose.runtime.saveable.SaverScope { true }.save(whole) }!!
        assertEquals(whole.options, saver.restore(saved)!!.options)
    }

    @Test
    fun `kazda ukryta czesc ktora byloby widac da sie przywrocic`() {
        val state = Viewer3DState(Focus.Skeleton, "przod", Options(muscles = true))
        state.show(Model3D.read(File(assets, Variant(Quality.LOW).file).inputStream()), Sex.MALE)
        // Jądro jest zarazem częścią widoku mięśni i narządem.
        listOf("jadro", "watroba", "krawiecki").forEach(state::hide)
        fun shown(o: Options): List<String> { state.options = o.copy(hidden = state.options.hidden); return state.hidden }
        assertEquals(listOf("jadro", "krawiecki"), shown(Options(muscles = true)))
        assertEquals(listOf("jadro", "watroba"), shown(Options(organs = true)))
        assertEquals(listOf("jadro", "watroba", "krawiecki"), shown(Options(muscles = true, organs = true)))
        assertEquals(emptyList<String>(), shown(Options(nerves = true)))
    }

    @Test
    fun `po ukryciu komory widac zastawki serca`() {
        val heart = Topic.of(content, Topic.organ("serce"))!!
        val own = Viewer3DState(heart.focus, heart.view, heart.options)
        rule.setContent { AnatotekaTheme(false) { Model3DScreen(content, heart, own, variant, { variant = it }, {}, {}) } }
        rule.waitUntil(20_000) { own.camera != null }
        surface().performTouchInput { click(center) }
        rule.mainClock.advanceTimeBy(1_000)
        rule.runOnIdle { assertEquals("komora_prawa", own.picked!!.id) }
        rule.onNodeWithText("Ukryj").performClick()
        rule.runOnIdle { assertTrue(own.layers!!.solid.none { it.part.id == "komora_prawa" } && own.layers!!.solid.any { it.part.id == "zastawki" }) }
        rule.onNodeWithText("Cofnij").performClick()
        rule.runOnIdle { assertEquals(heart.options, own.options) }
    }

    @Test
    fun `torebke stawowa mozna nazwac ukryc i przywrocic`() {
        val knee = Topic.of(content, Topic.joint("kolanowy"))!!
        val own = Viewer3DState(knee.focus, knee.view, knee.options)
        rule.setContent { AnatotekaTheme(false) { Model3DScreen(content, knee, own, variant, { variant = it }, { opened = it }, {}) } }
        rule.waitUntil(20_000) { own.camera != null }
        rule.runOnIdle { own.picked = Picked(PartKind.JOINT, "torebka_kolana") }
        rule.onNodeWithText("Torebka stawowa").assertIsDisplayed()
        rule.onNodeWithText("Pokaż").assertDoesNotExist()
        rule.onNodeWithText("Ukryj").performClick()
        fun shown(id: String) = own.layers!!.let { l -> l.solid + l.ghosts }.any { it.part.id == id }
        rule.runOnIdle { assertFalse(shown("torebka_kolana")) }
        rule.onNodeWithText("Cofnij").performClick()
        rule.runOnIdle { assertEquals(knee.options, own.options) }

        rule.onNodeWithText("Sąsiednie więzadła").performClick()
        rule.onNodeWithText("Sąsiednie mięśnie").performClick()
        rule.runOnIdle {
            assertTrue(shown("w_krzyzowe_przednie") && shown("krawiecki"))
            own.hide("krawiecki")
            val saver = Viewer3DState.saver(knee)
            val saved = with(saver) { androidx.compose.runtime.saveable.SaverScope { true }.save(own) }!!
            assertEquals(own.options, saver.restore(saved)!!.options)
            assertEquals(own.camera, saver.restore(saved)!!.camera)
        }
        rule.onNodeWithText("Cofnij").assertIsDisplayed()
    }

    @Test
    fun `w calym ciele torebka ma nazwe swojego stawu`() {
        val joints = Topic.of(content, Topic.ALL_JOINTS)!!
        val whole = Viewer3DState(joints.focus, joints.view, joints.options)
        rule.setContent { AnatotekaTheme(false) { Model3DScreen(content, joints, whole, variant, { variant = it }, { opened = it }, {}) } }
        rule.waitUntil(20_000) { whole.camera != null }
        rule.runOnIdle { whole.picked = Picked(PartKind.JOINT, "torebka_kolana.l") }
        rule.onNodeWithText("Staw kolanowy: Torebka stawowa", substring = true).assertIsDisplayed()
        rule.onNodeWithText("Pokaż").performClick()
        assertEquals("staw/kolanowy", opened)
        rule.runOnIdle { whole.hide("torebka_kolana.l") }
        rule.onNodeWithText("Cofnij").assertIsDisplayed()
        // Po wyłączeniu stawów nie ma czego przywracać.
        rule.onNodeWithText("Stawy").performClick()
        rule.onNodeWithText("Cofnij").assertDoesNotExist()
        rule.onNodeWithText("Powięzie").performClick()
        rule.runOnIdle { assertTrue(whole.layers!!.ghosts.any { it.part.id == "powiez_szeroka" } && whole.layers!!.solid.none { it.part.kind == PartKind.JOINT }) }
    }

    @Test
    fun `cofnij pomija miesnie ktorych w tej warstwie nie widac`() {
        val whole = Viewer3DState(body.focus, body.view, body.options)
        rule.setContent { AnatotekaTheme(false) { Model3DScreen(content, body, whole, variant, { variant = it }, {}, {}) } }
        rule.waitUntil(20_000) { whole.model != null }
        val shallow = whole.model!!.bodyMuscles.first { whole.model!!.depth(it.id) == 1 }.id
        val deep = whole.model!!.bodyMuscles.first { whole.model!!.depth(it.id) == 3 }.id
        rule.runOnIdle { whole.hide(deep); whole.hide(shallow) }
        rule.onNodeWithText("Najgłębsze").performClick()
        rule.onNodeWithText("Cofnij").performClick()
        rule.runOnIdle { assertEquals(listOf(shallow), whole.options.hidden) }
        rule.onNodeWithText("Cofnij").assertDoesNotExist()
        rule.onNodeWithText("Wszystkie").performClick()
        rule.onNodeWithText("Cofnij").performClick()
        rule.runOnIdle { assertTrue(whole.options.hidden.isEmpty()) }
    }

    @Test
    fun `widok wraca po obrocie telefonu i po zajrzeniu na strone miesnia`() {
        val restoration = StateRestorationTester(rule)
        lateinit var current: Viewer3DState
        restoration.setContent {
            AnatotekaTheme(false) {
                val whole = rememberSaveable(saver = Viewer3DState.saver(body)) { Viewer3DState(body.focus, body.view, body.options) }
                current = whole
                Model3DScreen(content, body, whole, variant, { variant = it }, {}, {})
            }
        }
        rule.waitUntil(20_000) { current.camera != null }
        surface().performTouchInput { swipe(center, center + Offset(250f, 80f), 200) }
        rule.mainClock.advanceTimeBy(1_000)
        rule.runOnIdle { current.hide("posladkowy_wielki"); current.hide("naramienny") }
        rule.onNodeWithText("Prześwietl kości").performClick()
        val before = current
        restoration.emulateSavedInstanceStateRestore()
        rule.runOnIdle {
            assertNotSame(before, current)
            assertEquals(before.options, current.options)
            assertEquals(listOf("posladkowy_wielki", "naramienny"), current.options.hidden)
            assertTrue(same(before.camera!!, current.camera!!))
        }
        rule.onNodeWithText("Cofnij").assertIsDisplayed()
    }

    @Test
    fun `znaki plci zmieniaja model i zostawiaja reszte widoku`() {
        open()
        rule.onNodeWithText("Przyczepy").performClick()
        val before = camera
        val male = state.model!!
        rule.onNodeWithContentDescription("Mężczyzna").assertIsSelected()
        rule.onNodeWithContentDescription("Kobieta").performClick()
        rule.waitUntil(20_000) { state.model !== male }
        assertEquals(Variant(Quality.LOW, Sex.FEMALE), variant)
        rule.onNodeWithContentDescription("Kobieta").assertIsSelected()
        assertTrue("bark kobiety jest niżej", camera.z < before.z - 0.02f)
        assertEquals(before.yaw, camera.yaw, 0f)
        assertTrue(state.options.attachments)
        val female = state.model!!
        rule.onNodeWithContentDescription("Mężczyzna").performClick()
        rule.waitUntil(20_000) { state.model !== female }
        assertEquals(before.z, camera.z, 0.003f)
    }

    @Test
    fun `miesien tylko u mezczyzn nie ma przelacznika`() {
        val only = Topic.of(content, Topic.muscle("dzwigacz_jadra"))!!
        val own = Viewer3DState(only.focus, only.view)
        variant = Variant(Quality.LOW, Sex.FEMALE)
        rule.setContent { AnatotekaTheme(false) { Model3DScreen(content, only, own, variant, { variant = it }, {}, {}) } }
        rule.waitUntil(20_000) { own.camera != null }
        rule.onNodeWithContentDescription("Kobieta").assertDoesNotExist()
        rule.runOnIdle { assertTrue(own.layers!!.solid.any { it.part.id == "dzwigacz_jadra" }) }
    }

    @Test
    fun `podglad na stronie miesnia obraca sie i otwiera pelny ekran`() {
        var full = 0
        rule.setContent { AnatotekaTheme(false) { InlineViewer3D(state, variant, { variant = it }, muscle.name, { full++ }) } }
        ready()
        val before = camera
        surface().performTouchInput { swipe(center, center + Offset(250f, 0f), 200) }
        rule.mainClock.advanceTimeBy(1_000)
        assertNotEquals(before.yaw, camera.yaw)
        assertEquals(0, full)
        surface().performTouchInput { click(center) }
        rule.mainClock.advanceTimeBy(1_000)
        assertEquals(1, full)
    }
}
