package io.github.arekde.anatoteka

import android.graphics.Bitmap
import android.opengl.GLES30.*
import android.util.Log
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import io.github.arekde.anatoteka.data.Content
import io.github.arekde.anatoteka.three.Camera
import io.github.arekde.anatoteka.three.Egl
import io.github.arekde.anatoteka.three.Model3D
import io.github.arekde.anatoteka.three.Options
import io.github.arekde.anatoteka.three.Quality
import io.github.arekde.anatoteka.three.Renderer
import io.github.arekde.anatoteka.three.Scene
import io.github.arekde.anatoteka.three.Sex
import io.github.arekde.anatoteka.three.Variant
import io.github.arekde.anatoteka.three.boneTexture
import io.github.arekde.anatoteka.three.bounds
import io.github.arekde.anatoteka.three.layers
import io.github.arekde.anatoteka.three.pick
import io.github.arekde.anatoteka.ui.Topic
import java.io.File
import java.nio.ByteBuffer
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith

/** Rysuje na prawdziwym GPU urządzenia, bez ekranu. Obrazy trafiają do cache/render. */
@RunWith(AndroidJUnit4::class)
class RenderTest {
    private val context = InstrumentationRegistry.getInstrumentation().targetContext
    private val w = 1080
    private val h = 1350

    private fun image(): Bitmap {
        val buf = ByteBuffer.allocateDirect(w * h * 4)
        glReadPixels(0, 0, w, h, GL_RGBA, GL_UNSIGNED_BYTE, buf)
        val raw = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888).apply { copyPixelsFromBuffer(buf) }
        return Bitmap.createBitmap(raw, 0, 0, w, h, android.graphics.Matrix().apply { postScale(1f, -1f) }, false)
    }

    @Test
    fun rysujeWszystkieTryby() {
        val dir = File(context.cacheDir, "render").apply { mkdirs() }
        val content = Content.load(context, "pl")
        val egl = Egl(null, w, h)
        try {
            for (variant in Sex.entries.flatMap { sex -> Quality.entries.map { Variant(it, sex) } }) {
                val label = "${variant.sex}_${variant.quality}"
                val t0 = System.nanoTime()
                val model = context.assets.open(variant.file).use(Model3D::read)
                val t1 = System.nanoTime()
                val renderer = Renderer(model, boneTexture(context))
                glFinish()
                Log.i("AnatotekaRender", "$label wczytanie ${(t1 - t0) / 1_000_000} ms, wysłanie na GPU ${(System.nanoTime() - t1) / 1_000_000} ms, ${glGetString(GL_RENDERER)}")

                fun layers(route: String, options: Options?) = Topic.of(content, route)!!.let { t -> t to layers(model, t.focus, options ?: t.options, null) }
                fun shot(name: String, route: String, view: String? = null, options: Options? = null, zoom: Float = 1f) {
                    val (topic, layers) = layers(route, options)
                    val c = Camera.framing(model.bounds(topic.focus), view ?: topic.view, w.toFloat() / h).let { it.copy(distance = it.distance / zoom) }
                    renderer.draw(Scene(c, layers), w, h)
                    val bmp = image()
                    assertEquals(GL_NO_ERROR, glGetError())
                    val colors = HashSet<Int>()
                    for (y in 0 until h step 9) for (x in 0 until w step 9) colors += bmp.getPixel(x, y)
                    assertTrue("$name: pusty obraz", colors.size > 150)
                    File(dir, "${label}_$name.png").outputStream().use { bmp.compress(Bitmap.CompressFormat.PNG, 100, it) }
                }
                shot("naramienny_przyczepy", "miesien/naramienny", options = Options(attachments = true))
                shot("triceps_nerw", "miesien/trojglowy_ramienia", options = Options(nerves = true))
                shot("szkielet", "szkielet/kosci")
                shot("szkielet_tyl", "szkielet/kosci", view = "tyl", zoom = 2.5f)
                shot("wszystkie_nerwy", "szkielet/nerwy")
                shot("cialo", Topic.ALL_MUSCLES)
                shot("cialo_tyl", Topic.ALL_MUSCLES, view = "tyl")
                shot("cialo_bok", Topic.ALL_MUSCLES, view = "bok", zoom = 2.2f)
                shot("glowa", Topic.ALL_MUSCLES, options = Options(muscles = true, hidden = listOf("szeroki_szyi")), zoom = 1.4f)
                shot("cialo_srodkowe", Topic.ALL_MUSCLES, options = Options(muscles = true, depth = 2))
                shot("cialo_glebokie", Topic.ALL_MUSCLES, view = "tyl", options = Options(muscles = true, depth = 3))
                shot("cialo_nerwy", Topic.ALL_MUSCLES, options = Options(muscles = true, nerves = true, depth = 3))
                shot("cialo_miednica", Topic.ALL_MUSCLES, zoom = 4f)
                shot("ucho_srodkowe", "miesien/ucha_srodkowego")
                shot("jezyk", "miesien/wewnetrzne_jezyka")
                shot("cewka", "miesien/zwieracz_cewki", options = Options(attachments = true))
                shot("oko", "miesien/proste_oka")
                shot("stopa", "miesien/przywodziciel_palucha", options = Options(attachments = true))
                shot("posladek", "miesien/posladkowy_sredni", options = Options(muscles = true))
                shot("pasmo", "miesien/naprezacz_powiezi")
                shot("pasmo_przyczepy", "miesien/naprezacz_powiezi", options = Options(attachments = true))
                shot("brzuch_przyczepy", "miesien/poprzeczny_brzucha", options = Options(attachments = true))
                shot("oko_przyczepy", "miesien/proste_oka", options = Options(attachments = true))
                shot("przeponowy", "nerw/przeponowy", options = Options(muscles = true, xray = true))
                shot("splot_szyjny", "nerw/splot_szyjny")
                shot("splot_krzyzowy", "nerw/splot_krzyzowy")
                shot("lopatka", "kosc/lopatka")
                shot("klinowa", "kosc/klinowa")
                shot("nadgarstek", "kosc/nadgarstek", options = Options())
                shot("promieniowy", "nerw/promieniowy")
                shot("promieniowy_miesnie", "nerw/promieniowy", options = Options(muscles = true))
                shot("kulszowy", "nerw/kulszowy")
                shot("twarzowy", "nerw/cz7")
                shot("splot", "nerw/splot_ramienny", options = Options(nerves = true))
                shot("naczynia", Topic.ALL_VESSELS)
                shot("narzady", Topic.ALL_ORGANS)
                shot("aorta", "naczynie/aorta")
                shot("naczynia_mozgu", "naczynie/mozgu")
                shot("serce", "narzad/serce")
                shot("mozg", "narzad/mozg")
                shot("oko_budowa", "narzad/oko")
                shot("komory_mozgu", "narzad/komory_mozgu")
                shot("rdzen", "narzad/rdzen_drogi")
                shot("kolano", "staw/kolanowy")
                shot("kolano_sasiedzi", "staw/kolanowy", options = Options(joints = true, muscles = true))
                shot("krzyzowe", "staw/kolano_wewnatrz")
                shot("kanal_stepu", "staw/kanal_stepu", options = Options(muscles = true))
                shot("powiez_brzucha", "staw/powiez_brzucha")
                shot("powiez_uda", "staw/powiez_uda")
                shot("stawy", Topic.ALL_JOINTS)
                shot("powiezie", Topic.ALL_MUSCLES, view = "tyl", options = Options(muscles = true, joints = true, fasciae = true))
                shot("miednica", if (variant.sex == Sex.FEMALE) "narzad/macica" else "narzad/prostata")

                for ((name, route, options) in listOf(
                    Triple("typowa", "miesien/dwuglowy_ramienia", null),
                    Triple("szkielet", "szkielet/kosci", null),
                    Triple("całe ciało", Topic.ALL_MUSCLES, null),
                    Triple("nerw", "nerw/promieniowy", null),
                    Triple("kość prześwietlona", "kosc/lopatka", null),
                    Triple("naczynia", Topic.ALL_VESSELS, null),
                    Triple("narządy", Topic.ALL_ORGANS, null),
                    Triple("stawy", Topic.ALL_JOINTS, null),
                    Triple("powięź", "staw/powiez_brzucha", null),
                    Triple("najcięższa", Topic.ALL_MUSCLES, Options(muscles = true, nerves = true, vessels = true, organs = true, joints = true, fasciae = true, xray = true)),
                )) {
                    val (topic, layers) = layers(route, options)
                    val c = Camera.framing(model.bounds(topic.focus), "tyl", w.toFloat() / h)
                    repeat(10) { renderer.draw(Scene(c, layers), w, h) }
                    glFinish()
                    val t = System.nanoTime()
                    repeat(60) { renderer.draw(Scene(c.copy(yaw = it * 6f), layers), w, h); glFinish() }
                    val frame = (System.nanoTime() - t) / 60 / 1e6
                    val p = System.nanoTime()
                    var hits = 0
                    repeat(20) { if (model.pick(layers, c, w * (0.3f + it * 0.02f), h * 0.45f, w, h, 60f) != null) hits++ }
                    Log.i("AnatotekaRender", "$label scena $name: ${"%.1f".format(frame)} ms na klatkę, stuknięcie ${"%.1f".format((System.nanoTime() - p) / 20 / 1e6)} ms ($hits/20 trafień)")
                }
            }
        } finally {
            egl.release()
        }
    }
}
