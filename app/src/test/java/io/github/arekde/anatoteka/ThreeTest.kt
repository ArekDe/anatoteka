package io.github.arekde.anatoteka

import io.github.arekde.anatoteka.three.Box
import io.github.arekde.anatoteka.three.Camera
import io.github.arekde.anatoteka.three.Focus
import io.github.arekde.anatoteka.three.Model3D
import io.github.arekde.anatoteka.three.Options
import io.github.arekde.anatoteka.three.PartKind
import io.github.arekde.anatoteka.three.Picked
import io.github.arekde.anatoteka.three.Quality
import io.github.arekde.anatoteka.three.Sex
import io.github.arekde.anatoteka.three.Tissue
import io.github.arekde.anatoteka.three.Variant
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
    private val models by lazy { Sex.entries.flatMap { s -> Quality.entries.map { Variant(it, s) } }.associateWith { v -> File(assets, v.file).inputStream().use(Model3D::read) } }
    private fun muscles(v: Variant) = content.muscles.filter { it.only == null || it.only == v.sex }

    private fun topic(route: String) = Topic.of(content, route)!!
    private val routes = content.muscles.map { Topic.muscle(it.id) } + content.bones.map { Topic.bone(it.id) } +
        content.nerveList.map { Topic.nerve(it.id) } + content.vessels.map { Topic.vessel(it.id) } + content.organs.map { Topic.organ(it.id) } +
        content.joints.map { Topic.joint(it.id) } + Topic.SKELETON + Topic.ALL_JOINTS + Topic.ALL_NERVES + Topic.ALL_MUSCLES + Topic.ALL_VESSELS + Topic.ALL_ORGANS

    @Test
    fun `obie jakosci maja komplet miesni kosci i przyczepow`() {
        for (sex in Sex.entries) {
        val (low, high) = Quality.entries.map { models.getValue(Variant(it, sex)) }
        assertTrue(low.indices.capacity() < 0.6 * high.indices.capacity())
        for (m in muscles(Variant(sex = sex))) for (model in listOf(low, high)) {
            assertTrue(m.id, model.parts(PartKind.MUSCLE, m.id).isNotEmpty())
            assertTrue(m.id, model.bones(m.id).isNotEmpty())
            assertEquals("${m.id}: nieznana kość", model.bonesFor.getValue(m.id).size, model.bones(m.id).size)
            for (kind in listOf(PartKind.ORIGIN, PartKind.INSERTION))
                assertEquals("${m.id} $kind", high.parts(kind, m.id).isEmpty(), model.parts(kind, m.id).isEmpty())
        }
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
            assertEquals("$q", muscles(q).map { it.id }.toSet(), model.bodyMuscles.map { it.id.removeSuffix(".l") }.toSet())
            val vessels = content.vessels.flatMap { v -> v.parts.map { it.id } }
            assertEquals(vessels.size, vessels.toSet().size)
            assertEquals("$q", vessels.toSet(), model.vessels.map { it.id.removeSuffix(".l") }.toSet())
            val organs = content.organs.filter { it.only == null || it.only == q.sex }.flatMap { o -> o.parts.map { it.id } }
            assertEquals(organs.size, organs.toSet().size)
            fun named(vararg kinds: PartKind) = model.parts.filter { it.kind in kinds }.map { it.name }.toSet()
            assertEquals("$q", organs.toSet(), named(PartKind.ORGAN))
            // Więzadła, torebki, kaletki i powięzie. Kilka z nich to pasma, które rysuje też widok mięśni.
            val joints = content.joints.flatMap { j -> j.parts.map { it.id } }
            assertEquals(joints.size, joints.toSet().size)
            assertTrue("$q", named(PartKind.JOINT, PartKind.FASCIA).all { it in joints })
            assertTrue("$q", (joints.toSet() - named(PartKind.JOINT, PartKind.FASCIA)).all { it in named(PartKind.BACKDROP) })
            assertEquals("$q: pasmo bez strony", emptySet<String>(), named(PartKind.BACKDROP) - joints.toSet() - organs.toSet() - Model3D.EYE)
        }
    }

    @Test
    fun `szkielet jest symetryczny`() {
        val model = models.getValue(Variant())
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
    fun `model zenski ma kobiece proporcje i te same czesci`() {
        val (m, k) = Sex.entries.map { models.getValue(Variant(sex = it)) }
        fun Model3D.size(id: String, axis: Int) = Box.around(parts(PartKind.BONE, id)).extent(axis)
        fun Model3D.width(id: String) = -2 * Box.around(parts(PartKind.BONE, id)).lo[0]
        // Wzrost i szerokość barków względem mężczyzn: baza wymiarów ANSUR II podaje 0,93 i 0,88.
        assertEquals(0.927f, k.bounds(Focus.Skeleton).extent(2) / m.bounds(Focus.Skeleton).extent(2), 0.015f)
        assertEquals(0.89f, k.width("lopatka") / m.width("lopatka"), 0.03f)
        assertEquals("obie postacie stoją na tej samej podłodze", m.bounds(Focus.Skeleton).lo[2], k.bounds(Focus.Skeleton).lo[2], 0.003f)
        assertTrue("miednica jest niższa, ale prawie tak samo szeroka", k.size("miedniczna", 2) / m.size("miedniczna", 2) < 0.96f && k.width("miedniczna") / m.width("miedniczna") > 0.96f)
        // Poza narządami, które ma tylko jedna płeć, części są te same.
        fun Model3D.common() = parts.filter { it.kind != PartKind.ORGAN }.map { it.kind to it.id.removeSuffix(".l") }.toSet()
        assertEquals(setOf("dzwigacz_jadra", "jadro"), (m.common() - k.common()).map { it.second }.toSet())
        assertEquals(m.common() - k.common(), m.common().filter { it.second == "dzwigacz_jadra" || it.second == "jadro" }.toSet())
        assertTrue(m.common().containsAll(k.common()))
    }

    @Test
    fun `po zmianie plci kamera patrzy na te sama kosc`() {
        val (m, k) = Sex.entries.map { models.getValue(Variant(Quality.LOW, it)) }
        for (id in listOf("miedniczna", "udowa.l", "czolowa", "skokowa")) {
            val cam = Camera.framing(Box.around(m.parts(PartKind.BONE, id)), "przod", 0.8f)
            val there = cam.follow(m, k)
            val box = Box.around(k.parts(PartKind.BONE, id))
            assertTrue(id, (0..2).all { a -> floatArrayOf(there.x, there.y, there.z)[a] in box.lo[a] - 0.02f..box.hi[a] + 0.02f })
            assertEquals("skala zostaje, żeby było widać różnicę wielkości", cam.distance, there.distance, 0f)
            val back = there.follow(k, m)
            for ((a, b) in listOf(cam.x to back.x, cam.y to back.y, cam.z to back.z)) assertEquals(id, a, b, 0.004f)
        }
    }

    @Test
    fun `krazki i zeby nie wisza w powietrzu`() {
        val spine = (1..7).map { "krag_c$it" } + (1..12).map { "krag_th$it" } + (1..5).map { "krag_l$it" } + "krzyzowa"
        for ((v, model) in models) for (m in muscles(v)) {
            val shown = model.bonesFor.getValue(m.id)
            for ((above, below) in spine.drop(1).zipWithNext())
                assertEquals("${m.id}: krążek pod $above", above in shown && below in shown, above.replace("krag", "krazek") in shown)
            assertEquals("${m.id}: krążek nad kością guziczną", "krzyzowa" in shown && "guziczna" in shown, "krazek_guziczny" in shown)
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
            for (m in muscles(q)) {
                val sides = model.bodyMuscles.filter { it.id.removeSuffix(".l") == m.id }.partition { !it.id.endsWith(".l") }
                assertTrue("$q ${m.id}", sides.first.isNotEmpty() && (sides.second.isNotEmpty() || m.id in middle))
                assertTrue(m.id, model.depth(m.id) in 1..Model3D.DEPTHS && model.depth(m.id + ".l") == model.depth(m.id))
            }
            val shown = (1..Model3D.DEPTHS).map { d -> layers(model, Focus.Skeleton, Options(muscles = true, depth = d), null).solid.count { it.part in model.bodyMuscles } }
            assertTrue("$shown", shown[0] == model.bodyMuscles.size && shown[1] < shown[0] && shown[2] < shown[1] && shown[2] > 50)
            val triangles = layers(model, Focus.Skeleton, Options(muscles = true), null).solid.sumOf { it.part.indexCount } / 3
            assertTrue("$q: $triangles trójkątów w widoku całego ciała", triangles < if (q.quality == Quality.LOW) 800_000 else 1_500_000)
        }
    }

    @Test
    fun `w widoku ciala miesien mozna wskazac i zdjac`() {
        val model = models.getValue(Variant())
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
        val model = models.getValue(Variant())
        for (n in content.nerveList) for (id in n.muscles) {
            val a = Box.around(model.nerve(n.id))
            val b = Box.around(model.parts(PartKind.MUSCLE, id))
            for (i in 0..2) assertTrue("${n.id} i $id, oś $i", a.lo[i] - 0.03f < b.hi[i] && b.lo[i] - 0.03f < a.hi[i])
        }
    }

    @Test
    fun `kazdy widok ma temat na pierwszym planie i cos w srodku kadru`() {
        for (sex in Sex.entries) for (route in routes) {
            val t = topic(route)
            val model = models.getValue(t.variant(Variant(Quality.LOW, sex)))
            for (o in listOf(t.options, Options(attachments = true, muscles = true, nerves = true, xray = true), Options(muscles = true, nerves = true, vessels = true, organs = true, joints = true, fasciae = true))) {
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
        for ((v, model) in models.filterKeys { it.quality == Quality.HIGH }) for (m in muscles(v)) {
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
        for (route in routes) for (yaw in 0 until 360 step 30) for (aspect in listOf(0.5f, 0.8f)) {
            val t = topic(route)
            val b: Box = models.getValue(t.variant(Variant(Quality.LOW))).bounds(t.focus)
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
        val model = models.getValue(Variant())
        val focus = topic(route).focus
        val cam = Camera.framing(model.bounds(focus), view, 0.8f)
        return model.pick(layers(model, focus, options, null), cam, x, y, 800, 1000, 20f)
    }

    /** Punkt ekranu, w którym widać środkowy odcinek nerwu albo naczynia. */
    private fun onNerve(id: String, view: String, kind: PartKind = PartKind.NERVE, route: String = "nerw/$id"): Pair<Float, Float> {
        val model = models.getValue(Variant())
        val part = model.parts(kind, id).first()
        val at = (part.firstVertex + part.vertexCount / 2) * Model3D.VERTEX_BYTES
        val p = FloatArray(3) { a -> part.lo[a] + (model.vertices.getShort(at + a * 2).toInt() and 0xFFFF) / 65535f * part.size[a] }
        val s = project(Camera.framing(model.bounds(topic(route).focus), view, 0.8f).matrix(0.8f), p)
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
    fun `dotkniecie rozpoznaje naczynia i narzady`() {
        val (x, y) = onNerve("ramienna", "przod", PartKind.ARTERY, "naczynie/ramienna")
        assertEquals("obok cienkiej tętnicy też się liczy", Picked(PartKind.ARTERY, "ramienna"), tap("naczynie/ramienna", topic("naczynie/ramienna").options, "przod", x + 8, y))
        assertEquals(Picked(PartKind.ORGAN, "watroba"), tap("narzad/watroba", topic("narzad/watroba").options, "przod"))
        assertEquals("aorta" to "aorta_luk", content.vesselPart("aorta_luk")!!.let { (page, part) -> page.id to part.id })
        assertEquals("serce" to "komora_lewa", content.organPart("komora_lewa")!!.let { (page, part) -> page.id to part.id })
    }

    @Test
    fun `staw ma pelne kosci i wiezadla a przezroczysta torebke`() {
        for (model in models.values) {
            val knee = topic("staw/kolanowy")
            fun view(o: Options) = layers(model, knee.focus, o, null).let { l -> l.solid.map { it.part.id }.toSet() to l.ghosts.map { it.part.id }.toSet() }
            val (solid, ghosts) = view(knee.options)
            assertEquals(setOf("udowa", "piszczelowa", "strzalkowa", "rzepka"), solid.filter { model.parts(PartKind.BONE, it).isNotEmpty() }.toSet())
            assertTrue("w_rzepki" in solid && "w_poboczne_strzalkowe" in solid)
            assertTrue("reszta szkieletu i torebka prześwitują", ghosts.containsAll(listOf("udowa.l", "miedniczna", "torebka_kolana")))
            assertTrue("w_krzyzowe_przednie" !in solid + ghosts && "w_krzyzowe_przednie" in view(knee.options.copy(joints = true)).first)
            assertTrue("torebka_kolana" !in view(knee.options.copy(hidden = listOf("torebka_kolana"))).second)
        }
    }

    @Test
    fun `dotkniecie rozpoznaje wiezadlo torebke i powiez`() {
        val knee = topic("staw/kolanowy").options
        val (x, y) = onNerve("w_rzepki", "przod", PartKind.JOINT, "staw/kolanowy")
        assertEquals(Picked(PartKind.JOINT, "w_rzepki"), tap("staw/kolanowy", knee, "przod", x, y))
        assertEquals("mięsień prześwituje, więc nie zasłania więzadła", Picked(PartKind.JOINT, "w_rzepki"), tap("staw/kolanowy", knee.copy(muscles = true), "przod", x, y))
        val (u, v) = onNerve("torebka_kolana", "tyl", PartKind.JOINT, "staw/kolanowy")
        assertEquals(PartKind.JOINT, tap("staw/kolanowy", knee, "tyl", u, v)!!.kind)
        // Pod powięzią leży mięsień: widać go, ale wskazać można dopiero po jej zdjęciu.
        val chest = topic("staw/powiez_klatki").options
        val (s, t) = onNerve("powiez_piersiowa", "przod", PartKind.FASCIA, "staw/powiez_klatki")
        assertEquals(Picked(PartKind.FASCIA, "powiez_piersiowa"), tap("staw/powiez_klatki", chest, "przod", s, t))
        assertEquals("piersiowy_wiekszy", tap("staw/powiez_klatki", chest.copy(hidden = listOf("powiez_piersiowa")), "przod", s, t)!!.id)
        assertEquals("obok kręgosłupa", PartKind.FASCIA, tap(Topic.ALL_JOINTS, Options(fasciae = true, muscles = true), "tyl", 425f, 430f)?.kind)
    }

    @Test
    fun `czesci ktore zaslaniaja inne sa tylko na swojej stronie`() {
        for ((v, model) in models) {
            val all = layers(model, Focus.Skeleton, Options(muscles = true, organs = true, joints = true, fasciae = true), null).let { l -> (l.solid + l.ghosts).map { it.part }.toSet() }
            val own = model.parts.filter { it.kind == PartKind.ORGAN && (it.separate || it.seeThrough) }
            assertTrue(own.map { it.name }.containsAll(listOf("oplucna", "segment_4", "siec_wieksza")))
            assertTrue("$v", own.none { it in all })
            // Wszystko inne widać w widoku całego ciała. Gałkę oczną i kilka innych części ma i widok mięśni, i narządy: tu rysują je narządy.
            val missing = model.parts.filter { it.kind in listOf(PartKind.JOINT, PartKind.FASCIA, PartKind.BACKDROP, PartKind.ORGAN) && it !in own && it !in all && !(it.kind == PartKind.BACKDROP && model.isOrgan(it)) }
            assertEquals("$v", emptyList<String>(), missing.map { it.id })
        }
    }

    @Test
    fun `lewa kosc ma te sama strone co prawa`() {
        val model = models.getValue(Variant())
        val cam = Camera.framing(Box.around(model.parts(PartKind.BONE, "udowa.l")), "przod", 0.8f)
        val hit = model.pick(layers(model, Focus.Skeleton, Options(), null), cam, 400f, 500f, 800, 1000, 20f)
        assertEquals(Picked(PartKind.BONE, "udowa.l"), hit)
        assertEquals("udowa", content.bonePart(hit!!.id)!!.first.id)
    }
}
