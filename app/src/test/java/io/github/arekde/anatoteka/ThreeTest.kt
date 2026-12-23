package io.github.arekde.anatoteka

import io.github.arekde.anatoteka.three.Box
import io.github.arekde.anatoteka.three.Camera
import io.github.arekde.anatoteka.three.Focus
import io.github.arekde.anatoteka.three.Model3D
import io.github.arekde.anatoteka.three.Options
import io.github.arekde.anatoteka.three.PartKind
import io.github.arekde.anatoteka.three.Picked
import io.github.arekde.anatoteka.three.Quality
import io.github.arekde.anatoteka.three.Tissue
import io.github.arekde.anatoteka.three.bounds
import io.github.arekde.anatoteka.three.layers
import io.github.arekde.anatoteka.three.pick
import io.github.arekde.anatoteka.ui.Topic
import java.io.File
import kotlin.math.abs
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class ThreeTest {
    private val content = testContent()
    private val models by lazy { Quality.entries.associateWith { q -> File(assets, q.file).inputStream().use(Model3D::read) } }

    private fun topic(route: String) = Topic.of(content, route)!!
    private val routes = content.muscles.map { Topic.muscle(it.id) } + content.bones.map { Topic.bone(it.id) } +
        content.nerveList.map { Topic.nerve(it.id) } + Topic.SKELETON + Topic.ALL_NERVES + Topic.ALL_MUSCLES

    @Test
    fun `obie jakosci maja komplet miesni kosci i przyczepow`() {
        val (low, high) = Quality.entries.map(models::getValue)
        assertTrue(low.indices.capacity() < 0.6 * high.indices.capacity())
        for (m in content.muscles) for (model in listOf(low, high)) {
            assertTrue(m.id, model.parts(PartKind.MUSCLE, m.id).isNotEmpty())
            assertTrue(m.id, model.bones(m.id).isNotEmpty())
            assertEquals("${m.id}: nieznana kość", model.bonesFor.getValue(m.id).size, model.bones(m.id).size)
            for (kind in listOf(PartKind.ORIGIN, PartKind.INSERTION))
                assertEquals("${m.id} $kind", high.parts(kind, m.id).isEmpty(), model.parts(kind, m.id).isEmpty())
        }
    }

    @Test
    fun `kazda kosc i kazdy nerw ma nazwe i odwrotnie`() {
        for ((q, model) in models) {
            val named = content.bones.flatMap { b -> b.parts.map { it.id } }
            assertEquals(named.size, named.toSet().size)
            assertEquals("$q", named.toSet(), model.skeleton.map { it.id.removeSuffix(".l") }.toSet())
            // Sploty lędźwiowy i krzyżowy pokazują w modelu swoje gałęzie.
            assertEquals("$q", content.nerveList.map { it.id }.toSet() - setOf("splot_ledzwiowy", "splot_krzyzowy"), model.nerves.map { it.id.removeSuffix(".l") }.toSet())
            assertTrue("$q", content.nerveList.all { model.nerve(it.id).isNotEmpty() })
            assertEquals("$q", content.muscles.map { it.id }.toSet(), model.bodyMuscles.map { it.id.removeSuffix(".l") }.toSet())
        }
    }

    @Test
    fun `szkielet jest symetryczny`() {
        val model = models.getValue(Quality.HIGH)
        val left = model.skeleton.filter { it.id.endsWith(".l") }
        assertEquals(93, left.size)
        for (l in left) {
            val a = Box.around(listOf(l))
            val b = Box.around(model.parts(PartKind.BONE, l.id.removeSuffix(".l")))
            assertTrue("${l.id} leży po lewej stronie ciała", a.center[0] > 0 && b.center[0] < 0)
            assertEquals(l.id, a.center[0], -b.center[0], 0.004f)
            for (i in 1..2) assertEquals(l.id, a.center[i], b.center[i], 0.004f)
        }
        val body = model.bounds(Focus.Skeleton)
        assertTrue("wzrost ${body.extent(2)}", body.extent(2) in 1.5f..1.9f)
    }

    @Test
    fun `krazki i zeby nie wisza w powietrzu`() {
        val spine = (1..7).map { "krag_c$it" } + (1..12).map { "krag_th$it" } + (1..5).map { "krag_l$it" } + "krzyzowa"
        for (model in models.values) for (m in content.muscles) {
            val shown = model.bonesFor.getValue(m.id)
            for ((above, below) in spine.drop(1).zipWithNext())
                assertEquals("${m.id}: krążek pod $above", above in shown && below in shown, above.replace("krag", "krazek") in shown)
            for ((teeth, jaw) in listOf("zeby_gorne" to "szczeka", "zeby_dolne" to "zuchwa")) if (teeth in shown) assertTrue("${m.id}: $teeth", jaw in shown)
        }
    }

    @Test
    fun `chrzastki i zeby maja wlasny kolor`() {
        for (model in models.values) {
            fun tissue(id: String) = model.parts(PartKind.BONE, id).map { it.tissue }.toSet()
            for (id in listOf("udowa", "czolowa", "krag_l4")) assertEquals(id, setOf(Tissue.BONE), tissue(id))
            for (id in listOf("krazek_l4", "chrzastki_zebrowe", "naglosnia", "chrz_skrzydlowe.l")) assertEquals(id, setOf(Tissue.CARTILAGE), tissue(id))
            assertEquals(setOf(Tissue.TOOTH), tissue("zeby_gorne") + tissue("zeby_dolne.l"))
            val colors = layers(model, Focus.Skeleton, Options(), null).solid.groupBy({ it.part.tissue }, { it.color }).mapValues { it.value.toSet().single() }
            assertEquals(3, colors.values.toSet().size)
        }
    }

    @Test
    fun `cale cialo ma miesnie po obu stronach i trzy warstwy`() {
        // Te mięśnie leżą pośrodku albo ich obie połowy są jedną częścią.
        val middle = setOf("przepona", "zwieracz_odbytu", "zwieracz_cewki")
        for ((q, model) in models) {
            assertEquals(model.bodyMuscles.size, model.bodyMuscles.toSet().size)
            for (m in content.muscles) {
                val sides = model.bodyMuscles.filter { it.id.removeSuffix(".l") == m.id }.partition { !it.id.endsWith(".l") }
                assertTrue("$q ${m.id}", sides.first.isNotEmpty() && (sides.second.isNotEmpty() || m.id in middle))
                assertTrue(m.id, model.depth(m.id) in 1..Model3D.DEPTHS && model.depth(m.id + ".l") == model.depth(m.id))
            }
            val shown = (1..Model3D.DEPTHS).map { d -> layers(model, Focus.Skeleton, Options(muscles = true, depth = d), null).solid.count { it.part in model.bodyMuscles } }
            assertTrue("$shown", shown[0] == model.bodyMuscles.size && shown[1] < shown[0] && shown[2] < shown[1] && shown[2] > 50)
            val triangles = layers(model, Focus.Skeleton, Options(muscles = true), null).solid.sumOf { it.part.indexCount } / 3
            assertTrue("$q: $triangles trójkątów w widoku całego ciała", triangles < if (q == Quality.LOW) 800_000 else 1_500_000)
        }
    }

    @Test
    fun `w widoku ciala miesien mozna wskazac i zdjac`() {
        val model = models.getValue(Quality.HIGH)
        val thigh = Camera.framing(Box.around(model.parts(PartKind.BONE, "udowa.l")), "przod", 0.8f)
        fun hit(o: Options) = model.pick(layers(model, Focus.Skeleton, o, null), thigh, 400f, 500f, 800, 1000, 20f)!!
        val first = hit(Options(muscles = true))
        assertEquals(Picked(first.kind, "czworoglowy_uda.l"), first)
        val under = hit(Options(muscles = true, hidden = listOf(first.id)))
        assertTrue("$under", under != first)
        assertEquals("kość bez mięśni", Picked(PartKind.BONE, "udowa.l"), hit(Options()))
    }

    @Test
    fun `nerw biegnie przy unerwianych miesniach`() {
        val model = models.getValue(Quality.HIGH)
        for (n in content.nerveList) for (id in n.muscles) {
            val a = Box.around(model.nerve(n.id))
            val b = Box.around(model.parts(PartKind.MUSCLE, id))
            for (i in 0..2) assertTrue("${n.id} i $id, oś $i", a.lo[i] - 0.03f < b.hi[i] && b.lo[i] - 0.03f < a.hi[i])
        }
    }

    @Test
    fun `kazdy widok ma temat na pierwszym planie i cos w srodku kadru`() {
        val model = models.getValue(Quality.LOW)
        for (route in routes) {
            val t = topic(route)
            for (o in listOf(t.options, Options(attachments = true, muscles = true, nerves = true, xray = true))) {
                val l = layers(model, t.focus, o, null)
                assertTrue(route, l.solid.isNotEmpty() || l.ghosts.isNotEmpty())
                val drawn = (l.solid + l.ghosts).map { it.part }
                assertEquals("$route: część narysowana dwa razy", drawn.size, drawn.toSet().size)
            }
            val b = model.bounds(t.focus)
            assertTrue(route, (0..2).all { b.extent(it) in 0f..1.9f })
        }
    }

    @Test
    fun `dane siatek sa poprawne`() {
        for ((q, model) in models) for (p in model.parts) {
            assertEquals(0, p.indexCount % 3)
            assertTrue(p.vertexCount in 3..65_536)
            for (i in 0 until p.indexCount) {
                val v = model.indices.getShort((p.firstIndex + i) * 2).toInt() and 0xFFFF
                assertTrue("$q ${p.id}", v < p.vertexCount)
            }
            for (v in 0 until p.vertexCount step 37) {
                val at = (p.firstVertex + v) * Model3D.VERTEX_BYTES + 8
                val n = (0..2).sumOf { val c = model.vertices.get(at + it) / 127.0; c * c }
                assertTrue("$q ${p.kind} ${p.id}: normalna $n", n in 0.9..1.1)
            }
        }
    }

    @Test
    fun `przyczepy leza przy swoim miesniu`() {
        val model = models.getValue(Quality.HIGH)
        for (m in content.muscles) {
            val b = model.bounds(Focus.Muscle(m.id, m.nerves))
            for (p in model.parts(PartKind.ORIGIN, m.id) + model.parts(PartKind.INSERTION, m.id)) for (a in 0..2) {
                val c = p.lo[a] + p.size[a] / 2
                assertTrue("${m.id} ${p.kind} oś $a: $c poza ${b.lo[a]}..${b.hi[a]}", c in b.lo[a] - 0.03f..b.hi[a] + 0.03f)
            }
        }
    }

    private fun project(m: FloatArray, p: FloatArray): FloatArray {
        val c = FloatArray(4) { r -> m[r] * p[0] + m[4 + r] * p[1] + m[8 + r] * p[2] + m[12 + r] }
        return floatArrayOf(c[0] / c[3], c[1] / c[3], c[2] / c[3])
    }

    @Test
    fun `temat miesci sie w kadrze z kazdej strony`() {
        val model = models.getValue(Quality.LOW)
        for (route in routes) for (yaw in 0 until 360 step 30) for (aspect in listOf(0.5f, 0.8f)) {
            val b: Box = model.bounds(topic(route).focus)
            val mvp = Camera.framing(b, "przod", aspect).copy(yaw = yaw.toFloat()).matrix(aspect)
            for (i in 0..7) {
                val p = project(mvp, FloatArray(3) { a -> if (i shr a and 1 == 0) b.lo[a] else b.hi[a] })
                assertTrue("$route $yaw° $aspect: ${p.toList()}", p.all { abs(it) <= 1f })
            }
        }
    }

    @Test
    fun `kierunki ujec i gestow`() {
        val box = Box(floatArrayOf(-.1f, -.1f, 0f), floatArrayOf(.1f, .1f, .3f))
        val front = Camera.framing(box, "przod", 1f).copy(pitch = 0f)
        assertTrue("przód: kamera przed ciałem", front.eye[1] < -0.3f)
        assertTrue("bok: kamera po prawej stronie ciała", Camera.framing(box, "bok", 1f).eye[0] < -0.3f)
        assertTrue("podeszwa: kamera pod stopą", Camera.framing(box, "podeszwa", 1f).eye[2] < -0.3f)
        assertTrue("od góry: kamera nad ciałem", Camera.framing(box, "gora", 1f).eye[2] > 0.5f)
        // Punkt na przedniej powierzchni idzie za palcem w prawo i w dół.
        val point = floatArrayOf(0f, -.1f, .15f)
        val before = project(front.matrix(1f), point)
        val turned = project(front.rotate(60f, 0f, 1f).matrix(1f), point)
        val tilted = project(front.rotate(0f, 60f, 1f).matrix(1f), point)
        val moved = project(front.pan(100f, 50f, 1000).matrix(1f), front.let { floatArrayOf(it.x, it.y, it.z) })
        assertTrue(turned[0] > before[0] + .01f)
        assertTrue(tilted[1] < before[1] - .01f)
        assertEquals(0.2f, moved[0], 1e-3f)
        assertEquals(-0.1f, moved[1], 1e-3f)
        assertEquals(350f, Camera.lerp(front.copy(yaw = 340f), front.copy(yaw = 0f), .5f).yaw, 1e-2f)
    }

    private fun tap(route: String, options: Options, view: String, x: Float = 400f, y: Float = 500f): Picked? {
        val model = models.getValue(Quality.HIGH)
        val focus = topic(route).focus
        val cam = Camera.framing(model.bounds(focus), view, 0.8f)
        return model.pick(layers(model, focus, options, null), cam, x, y, 800, 1000, 20f)
    }

    /** Punkt ekranu, w którym widać środkowy odcinek nerwu. */
    private fun onNerve(id: String, view: String): Pair<Float, Float> {
        val model = models.getValue(Quality.HIGH)
        val part = model.parts(PartKind.NERVE, id).first()
        val at = (part.firstVertex + part.vertexCount / 2) * Model3D.VERTEX_BYTES
        val p = FloatArray(3) { a -> part.lo[a] + (model.vertices.getShort(at + a * 2).toInt() and 0xFFFF) / 65535f * part.size[a] }
        val s = project(Camera.framing(model.bounds(topic("nerw/$id").focus), view, 0.8f).matrix(0.8f), p)
        return (s[0] + 1) * 400f to (1 - s[1]) * 500f
    }

    @Test
    fun `stukniecie rozpoznaje miesnie kosci i nerwy`() {
        assertEquals(Picked(PartKind.MUSCLE, "naramienny"), tap("miesien/naramienny", Options(), "bok"))
        assertNull(tap("miesien/naramienny", Options(), "bok", 2f, 2f))
        val rhomboid = "miesien/rownolegloboczny_wiekszy"
        assertEquals(Picked(PartKind.MUSCLE, "rownolegloboczny_wiekszy"), tap(rhomboid, Options(), "tyl"))
        assertEquals("czworoboczny leży na wierzchu", Picked(PartKind.MUSCLE, "czworoboczny"), tap(rhomboid, Options(muscles = true), "tyl"))
        // Środek uda: z przodu kość, z tyłu nerw kulszowy.
        assertEquals(Picked(PartKind.BONE, "udowa"), tap("kosc/udowa", Options(), "przod"))
        val (x, y) = onNerve("kulszowy", "tyl")
        assertEquals(Picked(PartKind.NERVE, "kulszowy"), tap("nerw/kulszowy", Options(), "tyl", x + 12, y))
        // Czaszka zasłania nerw wzrokowy, dopóki jej nie prześwietlimy.
        val (u, v) = onNerve("cz2", "bok")
        assertEquals(PartKind.BONE, tap("nerw/cz2", Options(), "bok", u, v)!!.kind)
        assertEquals(Picked(PartKind.NERVE, "cz2"), tap("nerw/cz2", Options(xray = true), "bok", u, v))
    }

    @Test
    fun `lewa kosc ma te sama strone co prawa`() {
        val model = models.getValue(Quality.HIGH)
        val cam = Camera.framing(Box.around(model.parts(PartKind.BONE, "udowa.l")), "przod", 0.8f)
        val hit = model.pick(layers(model, Focus.Skeleton, Options(), null), cam, 400f, 500f, 800, 1000, 20f)
        assertEquals(Picked(PartKind.BONE, "udowa.l"), hit)
        assertEquals("udowa", content.bonePart(hit!!.id)!!.first.id)
    }
}
