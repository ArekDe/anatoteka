package io.github.arekde.anatoteka

import android.app.Presentation
import android.graphics.Bitmap
import android.graphics.PixelFormat
import android.hardware.display.DisplayManager
import android.media.ImageReader
import android.os.SystemClock
import android.util.Log
import android.view.MotionEvent
import android.view.View
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.ComposeView
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleRegistry
import androidx.lifecycle.setViewTreeLifecycleOwner
import androidx.savedstate.SavedStateRegistryController
import androidx.savedstate.SavedStateRegistryOwner
import androidx.savedstate.setViewTreeSavedStateRegistryOwner
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import io.github.arekde.anatoteka.data.Content
import io.github.arekde.anatoteka.three.Options
import io.github.arekde.anatoteka.three.PartKind
import io.github.arekde.anatoteka.three.Picked
import io.github.arekde.anatoteka.three.Quality
import io.github.arekde.anatoteka.three.Sex
import io.github.arekde.anatoteka.three.Variant
import io.github.arekde.anatoteka.ui.AnatotekaTheme
import io.github.arekde.anatoteka.ui.BoneScreen
import io.github.arekde.anatoteka.ui.JointScreen
import io.github.arekde.anatoteka.ui.Model3DScreen
import io.github.arekde.anatoteka.ui.MuscleScreen
import io.github.arekde.anatoteka.ui.NerveScreen
import io.github.arekde.anatoteka.ui.OrganScreen
import io.github.arekde.anatoteka.ui.Topic
import io.github.arekde.anatoteka.ui.VesselScreen
import io.github.arekde.anatoteka.ui.Viewer3DState
import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith

/** Prawdziwe ekrany z dotykiem na wirtualnym wyświetlaczu aplikacji: działa też przy zablokowanym telefonie. */
@RunWith(AndroidJUnit4::class)
class WindowTest {
    private val inst = InstrumentationRegistry.getInstrumentation()
    private val context = inst.targetContext
    private val w = 1080
    private val h = 2400
    private val reader = ImageReader.newInstance(w, h, PixelFormat.RGBA_8888, 3)
    private var last: Bitmap? = null

    private class Owner : SavedStateRegistryOwner {
        val registry = LifecycleRegistry(this)
        private val saved = SavedStateRegistryController.create(this).apply { performRestore(null) }
        override val lifecycle: Lifecycle get() = registry
        override val savedStateRegistry get() = saved.savedStateRegistry
    }

    private fun <T> main(block: () -> T): T {
        var r: Result<T>? = null
        inst.runOnMainSync { r = runCatching(block) }
        return r!!.getOrThrow()
    }

    private fun waitFor(what: String, block: () -> Boolean) {
        val end = SystemClock.uptimeMillis() + 10_000
        while (!main(block)) { check(SystemClock.uptimeMillis() < end) { "Brak: $what" }; Thread.sleep(30) }
    }

    /** Ostatnia klatka okna; po [settle] ms bez zmian zostaje poprzednia. */
    private fun shot(name: String, settle: Long = 900): Bitmap {
        Thread.sleep(settle)
        reader.acquireLatestImage()?.use { img ->
            val p = img.planes[0]
            val wide = Bitmap.createBitmap(p.rowStride / p.pixelStride, h, Bitmap.Config.ARGB_8888).apply { copyPixelsFromBuffer(p.buffer) }
            last = Bitmap.createBitmap(wide, 0, 0, w, h)
        }
        val bmp = checkNotNull(last) { "Okno nic nie narysowało" }
        File(context.cacheDir, "render").apply { mkdirs() }.resolve("$name.png").outputStream().use { bmp.compress(Bitmap.CompressFormat.PNG, 100, it) }
        return bmp
    }

    private fun touch(view: View, path: List<Pair<Float, Float>>) {
        val t0 = SystemClock.uptimeMillis()
        path.forEachIndexed { i, (x, y) ->
            val action = when (i) { 0 -> MotionEvent.ACTION_DOWN; path.lastIndex -> MotionEvent.ACTION_UP; else -> MotionEvent.ACTION_MOVE }
            main { MotionEvent.obtain(t0, SystemClock.uptimeMillis(), action, x, y, 0).let { view.dispatchTouchEvent(it); it.recycle() } }
            Thread.sleep(12)
        }
    }

    private fun Bitmap.differs(o: Bitmap): Float {
        var d = 0; var n = 0
        for (y in 300 until 1500 step 11) for (x in 0 until w step 11) { n++; if (getPixel(x, y) != o.getPixel(x, y)) d++ }
        return d.toFloat() / n
    }

    @Test
    fun podgladWOknie() {
        val content = Content.load(context, "pl")
        val muscle = content.muscle("naramienny")!!
        val topic = Topic.of(content, "miesien/naramienny")!!
        val state = Viewer3DState(topic.focus, topic.view, topic.options)
        val nerves = Topic.of(content, Topic.ALL_NERVES)!!
        val nerveState = Viewer3DState(nerves.focus, nerves.view, nerves.options)
        val body = Topic.of(content, Topic.ALL_MUSCLES)!!
        val bodyState = Viewer3DState(body.focus, body.view, body.options)
        var variant by mutableStateOf(Variant())
        var page by mutableStateOf("model")
        var dark by mutableStateOf(false)
        val owner = main { Owner() }
        val display = context.getSystemService(DisplayManager::class.java)
            .createVirtualDisplay("anatoteka-test", w, h, 420, reader.surface, DisplayManager.VIRTUAL_DISPLAY_FLAG_OWN_CONTENT_ONLY)
        val window = main {
            owner.registry.currentState = Lifecycle.State.RESUMED
            Presentation(context, display.display, android.R.style.Theme_Material_Light_NoActionBar_Fullscreen).apply {
                window!!.decorView.setViewTreeLifecycleOwner(owner)
                window!!.decorView.setViewTreeSavedStateRegistryOwner(owner)
                setContentView(ComposeView(this.context).apply {
                    setContent {
                        AnatotekaTheme(dark) {
                            Surface(color = MaterialTheme.colorScheme.background) {
                                when (page) {
                                    "model" -> Model3DScreen(content, topic, state, variant, { variant = it }, {}, {})
                                    "nerwy" -> Model3DScreen(content, nerves, nerveState, variant, { variant = it }, {}, {})
                                    "cialo" -> Model3DScreen(content, body, bodyState, variant, { variant = it }, {}, {})
                                    "kosc" -> BoneScreen(content, content.bone("ramienna")!!, variant, { variant = it }, {}) {}
                                    "staw" -> JointScreen(content, content.joint("kolanowy")!!, variant, { variant = it }, {}) {}
                                    "narzad" -> OrganScreen(content, content.organ("serce")!!, variant, { variant = it }, {}) {}
                                    "naczynie" -> VesselScreen(content, content.vessel("aorta")!!, variant, { variant = it }, {}) {}
                                    "nerw" -> NerveScreen(content, content.nerve("kulszowy")!!, variant, { variant = it }, {}) {}
                                    else -> MuscleScreen(content, muscle, variant, { variant = it }, {}) {}
                                }
                            }
                        }
                    }
                })
                show()
            }
        }
        try {
            val root = main { window.window!!.decorView }
            waitFor("model") { state.camera != null }
            val start = shot("okno_1_start")
            val yaw = main { state.camera!!.yaw }

            touch(root, (0..30).map { 300f + it * 14 to 900f })
            val turned = shot("okno_2_obrot")
            assertNotEquals(yaw, main { state.camera!!.yaw })
            assertNull(main { state.picked })
            assertTrue("obraz się obrócił", turned.differs(start) > 0.1f)

            touch(root, listOf(540f to 900f, 540f to 900f))
            shot("okno_3_nazwa")
            assertEquals(Picked(PartKind.MUSCLE, "naramienny"), main { state.picked })

            val high = main { state.model!! }
            main { state.picked = null; state.options = Options(attachments = true); variant = Variant(Quality.LOW) }
            waitFor("model oszczędny") { state.model !== high }
            assertTrue(main { state.model!!.indices.capacity() } < high.indices.capacity())
            shot("okno_4_przyczepy_oszczedna")
            main { state.options = Options(muscles = true, nerves = true); dark = true }
            shot("okno_5_sasiednie_ciemny")
            main { page = "nerwy"; dark = false; variant = Variant() }
            waitFor("szkielet") { nerveState.camera != null && nerveState.model != null }
            shot("okno_8_wszystkie_nerwy", 1500)
            // Pod palcem jest kręgosłup, a tuż przed nim gałęzie nerwu błędnego.
            val hit = main { nerveState.pick(540f, 640f, 40f); nerveState.picked }
            assertNotNull(hit)
            shot("okno_9_nerwy_nazwa")
            main { page = "cialo" }
            waitFor("całe ciało") { bodyState.camera != null && bodyState.model != null }
            val whole = shot("okno_12_cialo", 1500)
            main { listOf("naramienny", "piersiowy_wiekszy", "czworoboczny").forEach(bodyState::hide); bodyState.picked = Picked(PartKind.BODY_MUSCLE, "krawiecki") }
            assertTrue("mięśnie znikają", shot("okno_13_ukryte").differs(whole) > 0.01f)
            main { repeat(3) { bodyState.restoreLast() } }
            assertEquals("cofnięcie przywraca ten sam obraz", 0f, shot("okno_14_przywrocone").differs(whole), 0f)
            val male = main { bodyState.model!! }
            main { variant = Variant(sex = Sex.FEMALE) }
            waitFor("model żeński") { bodyState.model !== male }
            assertTrue("widać drugi model", shot("okno_15_kobieta", 1500).differs(whole) > 0.02f)
            val female = main { bodyState.model!! }
            main { variant = Variant() }
            waitFor("model męski") { bodyState.model !== female }
            assertTrue("po powrocie widok jest ten sam", shot("okno_16_powrot", 1500).differs(whole) < 0.02f)
            main { bodyState.options = bodyState.options.copy(organs = true, vessels = true, depth = 3); listOf("prosty_brzucha", "poprzeczny_brzucha").forEach(bodyState::hide) }
            assertTrue("widać narządy", shot("okno_17_narzady", 1500).differs(whole) > 0.02f)
            main { page = "narzad"; dark = true }
            shot("okno_18_narzad", 2000)
            main { page = "naczynie"; dark = false }
            shot("okno_19_naczynie", 2000)
            main { page = "staw" }
            shot("okno_20_staw", 2000)
            main { page = "kosc"; dark = true }
            shot("okno_10_kosc", 2000)
            main { page = "nerw"; dark = false }
            shot("okno_11_nerw", 2000)
            main { page = "miesien" }
            val before = shot("okno_6_strona", 1500)
            touch(root, (0..30).map { 300f + it * 14 to 900f })
            assertTrue("podgląd na stronie obraca się", shot("okno_7_strona_obrot").differs(before) > 0.05f)
            // Wielokrotne otwieranie i zamykanie nie może zostawiać wątków ani kontekstów OpenGL.
            val threads = Thread.activeCount()
            repeat(12) { i -> main { page = listOf("model", "nerwy", "kosc", "miesien")[i % 4] }; Thread.sleep(250) }
            Thread.sleep(500)
            Log.i("AnatotekaRender", "wątki przed $threads, po ${Thread.activeCount()}")
            assertTrue(Thread.activeCount() <= threads + 3)
            assertFalse(main { state.failed })
        } finally {
            main { window.dismiss(); owner.registry.currentState = Lifecycle.State.DESTROYED }
            display.release()
        }
    }
}
