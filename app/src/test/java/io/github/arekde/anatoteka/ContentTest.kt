package io.github.arekde.anatoteka

import io.github.arekde.anatoteka.data.Content
import io.github.arekde.anatoteka.quiz.QuizGenerator
import io.github.arekde.anatoteka.study.CardKind
import io.github.arekde.anatoteka.study.flashcards
import io.github.arekde.anatoteka.three.Sex
import io.github.arekde.anatoteka.ui.quizGroups
import java.io.File
import kotlin.random.Random
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Test

val assets = File("src/main/assets")
fun testContent(language: String = "pl") = Content.parse(File(assets, "tresc/$language.json").readText(), File(assets, "ilustracje.json").readText(), File(assets, "ilustracje_k.json").readText())

class ContentTest {
    private val content = testContent()

    @Test
    fun `kazdy miesien ma rysunek i miniature`() {
        assertEquals(180, content.muscles.size)
        for (m in content.muscles) {
            assertNotNull(m.id, content.mainImage(m.id))
            assertTrue(m.id, File(assets, "mini/${m.id}.webp").exists())
            content.illustrations(m.id).forEach { assertTrue(it.file, File(assets, it.file).exists()) }
        }
    }

    @Test
    fun `krocze ma osobne rysunki kobiety a reszta miesni wspolne`() {
        val own = content.muscles.map { it.id }.filter { content.illustrations(it, Sex.FEMALE) != content.illustrations(it) }
        assertEquals(setOf("dzwigacz_odbytu", "guziczny", "zwieracz_odbytu", "zwieracz_cewki", "krocza"), own.toSet())
        for (id in own) {
            val female = content.illustrations(id, Sex.FEMALE)
            assertFalse(id, female.first().isAttachments)
            female.forEach { assertTrue(it.file, it.file.endsWith("_k.webp") && File(assets, it.file).exists()) }
        }
    }

    @Test
    fun `fiszki maja unikalne id`() {
        val ids = content.flashcards().map { it.id }
        assertEquals(ids.size, ids.toSet().size)
        assertEquals(180 * 5 - content.muscles.count { it.imageNote.isNotEmpty() }, ids.size)
    }

    @Test
    fun `szukanie dziala bez polskich znakow i po lacinie`() {
        fun ids(q: String) = content.search(q, null).map { it.id }
        assertTrue("dzwigacz_lopatki" in ids("dźwigacz łopatki") && "dzwigacz_lopatki" in ids("dzwigacz lopatki"))
        assertEquals(listOf("naramienny"), ids("deltoideus"))
        assertEquals(listOf("naramienny", "obly_mniejszy"), ids("nerw pachowy"))
        assertTrue(ids("xyz").isEmpty())
    }

    @Test
    fun `strony kosci i nerwow sa kompletne`() {
        val muscles = content.muscles.map { it.id }.toSet()
        for (b in content.bones) {
            assertTrue(b.id, b.landmarks.isNotEmpty() && b.joints.isNotEmpty() && content.boneRegions.any { it.id == b.region })
            assertTrue(b.id, muscles.containsAll(b.origins + b.insertions))
            assertTrue(b.id, File(assets, "mini/kosc_${b.id}.webp").exists())
        }
        for (n in content.nerveList) {
            assertTrue(n.id, n.course.isNotBlank() && n.roots.isNotBlank() && content.nerveRegions.any { it.id == n.region })
            assertTrue(n.id, n.motor.isNotEmpty() || n.muscles.isNotEmpty() || n.sensory.isNotBlank() || n.id in setOf("rdzen", "pien_wspolczulny"))
            assertTrue(n.id, muscles.containsAll(n.muscles))
            assertTrue(n.id, File(assets, "mini/nerw_${n.id}.webp").exists())
        }
        for (v in content.vessels) {
            assertTrue(v.id, v.course.isNotBlank() && v.area.isNotBlank() && v.branches.isNotEmpty() && content.vesselRegions.any { it.id == v.region })
            assertTrue(v.id, v.parts.isNotEmpty() && v.organs.all { content.organPart(it) != null })
            assertTrue(v.id, File(assets, "mini/naczynie_${v.id}.webp").exists())
        }
        for (o in content.organs) {
            assertTrue(o.id, o.location.isNotBlank() && o.structure.isNotEmpty() && o.function.isNotBlank() && o.blood.isNotBlank() && content.organSystems.any { it.id == o.region })
            assertTrue(o.id, o.parts.isNotEmpty() && File(assets, "mini/narzad_${o.id}.webp").exists())
        }
        for (all in listOf("naczynia", "narzady")) assertTrue(File(assets, "mini/$all.webp").exists())
        assertEquals("nerki", content.searchOrgans("miedniczka", null).single().id)
        val eye = content.searchVessels("oczna", null).map { it.id }
        assertEquals("cały wyraz przed jego środkiem: „boczna” też zawiera „oczna”", "szyjna_wewnetrzna", eye.first())
        assertTrue("miedzyzebrowe" in eye)
        assertEquals("nazwa przed opisem", "aorta", content.searchVessels("aorta", null).first().id)
        // Każdy nerw wymieniony przy mięśniu ma swoją stronę, a ona wskazuje ten mięsień.
        for (m in content.muscles) for (n in m.nerves) assertTrue("${m.id} $n", m.id in content.nerve(n)!!.muscles)
        assertEquals("piersiowo_grzbietowy", content.searchNerves("najszerszy grzbietu", null).single().id)
        assertTrue(content.searchBones("żebro IV", null).any { it.id == "zebra" })
        assertEquals("lopatka", content.searchBones("nadpanewkowy", null).single().id)
    }

    @Test
    fun `strony stawow i powiezi sa kompletne`() {
        assertEquals(42, content.joints.size)
        val bones = content.bones.flatMap { b -> b.parts.map { it.id } }
        for (j in content.joints) {
            assertTrue(j.id, j.summary.isNotBlank() && j.structure.isNotEmpty() && j.parts.isNotEmpty() && content.jointRegions.any { it.id == j.region })
            assertTrue(j.id, bones.containsAll(j.bones) && j.muscles.all { content.muscle(it) != null })
            assertTrue("${j.id}: ruch bez mięśni", j.movements.all { content.musclesFor(it.function).isNotEmpty() })
            assertTrue(j.id, File(assets, "mini/staw_${j.id}.webp").exists())
            // Ze strony stawu można przejść na strony jego kości i z powrotem.
            if (j.joinsBones) assertTrue(j.id, content.bonesOf(j).let { pages -> pages.isNotEmpty() && pages.all { j in content.jointsOf(it) } })
            else assertTrue(j.id, j.movements.isEmpty() && content.bones.none { j in content.jointsOf(it) })
        }
        assertTrue(File(assets, "mini/stawy.webp").exists())
        assertTrue(content.jointRegions.all { r -> content.joints.any { it.region == r.id } })
        assertEquals("kolanowy", content.searchJoints("więzadło rzepki", null).first().id)
        assertEquals("biodrowy", content.searchJoints("articulatio coxae", "dolna").single().id)
        assertTrue(content.searchJoints("articulatio coxae", "gorna").isEmpty())
        assertTrue("dwuglowy_uda" in content.musclesFor("kolano_zgina").map { it.id })
        assertEquals("kolanowy" to "w_rzepki", content.jointPart("w_rzepki.l")!!.let { (page, part) -> page.id to part.id })
    }

    /** „Nie leży na kości” nie może się kłócić ze stronami kości. Jedyny wyjątek to chrząstki nosa, które też mają swoją stronę. */
    @Test
    fun `dopisek o przyczepach zgadza sie ze stronami kosci`() {
        val bones = content.bones.filter { it.id != "chrzastki_nosa" }
        for (m in content.muscles) {
            val note = content.missingAttachments(m)
            if (note == R.string.no_attachments || note == R.string.no_origin) assertFalse(m.id, bones.any { m.id in it.origins })
            if (note == R.string.no_attachments || note == R.string.no_insertion) assertFalse(m.id, bones.any { m.id in it.insertions })
        }
        val notes = listOf("naramienny", "glistowate", "ucha_srodkowego", "dzwigacz_powieki", "szeroki_szyi").map { content.missingAttachments(content.muscle(it)!!) }
        assertEquals(listOf(null, R.string.no_attachments, R.string.tiny_attachments, R.string.no_insertion, R.string.no_origin), notes)
    }

    @Test
    fun `pytanie ma dokladnie jedna prawdziwa odpowiedz`() {
        var asked = 0
        repeat(40) { seed ->
            val gen = QuizGenerator(content, Random(seed))
            for (m in content.muscles) for (kind in CardKind.entries) {
                val q = gen.question(m, kind) ?: continue
                asked++
                assertEquals(4, q.options.toSet().size)
                q.options.forEachIndexed { i, text ->
                    if (i == q.correct) return@forEachIndexed
                    val truthful = when (kind) {
                        CardKind.FUNCTION -> m.functions.any { mine -> content.functions.any { (id, t) -> t == text && content.areRelated(mine, id) } }
                        CardKind.NERVE -> m.nerves.any { mine -> content.nerves.any { (id, t) -> t == text && (id == mine || content.isWiderNerve(mine, id)) } }
                        CardKind.IMAGE -> text == m.name
                        CardKind.ORIGIN, CardKind.INSERTION -> {
                            val mine = (if (kind == CardKind.ORIGIN) m.origin else m.insertion).map { it.place }
                            text.split("; ").any { it in mine }
                        }
                    }
                    assertFalse("${m.id} $kind: „$text” też jest prawdziwe", truthful)
                }
            }
        }
        assertTrue(asked > 20_000)
    }

    @Test
    fun `kazda okolica ma swoje dzialy i fiszki`() {
        assertEquals(listOf("gorna", "dolna", "tulow", "glowa"), content.regions.map { it.id })
        assertTrue(content.groups.all { g -> content.regions.any { it.id == g.region } && content.muscles.any { it.group == g.id } })
        assertEquals(content.flashcards().size, content.regions.sumOf { content.flashcards(it.id).size })
        assertTrue(content.search("", "dolna").all { content.region(it) == "dolna" } && content.search("krawiecki", "dolna").size == 1)
    }

    /** Nazwa części mięśnia w odpowiedzi zdradzałaby, o który mięsień chodzi. */
    @Test
    fun `odpowiedzi nie zdradzaja nazwy miesnia`() {
        val gen = QuizGenerator(content, Random(1))
        for (id in listOf("czworoglowy_uda", "blizniacze", "dwubrzuscowy", "biodrowo_ledzwiowy", "dzwigacze_gardla")) for (kind in listOf(CardKind.ORIGIN, CardKind.INSERTION)) {
            val q = gen.question(content.muscle(id)!!, kind) ?: continue
            assertFalse(q.options[q.correct], Regex("(prosty uda|obszerny|bliźniaczy|brzusiec|mięsień|rylcowo-gardłowy)[^;]*:").containsMatchIn(q.options[q.correct]))
        }
    }

    @Test
    fun `quiz ma dziesiec pytan z wybranych dzialow`() {
        assertEquals(content.groups.map { it.id }.toSet(), quizGroups(content, emptyList()))
        assertEquals(setOf("ramie", "udo_przod"), quizGroups(content, listOf("gorna", "ramie", "dolna", "udo_przod")))
        assertTrue("sama okolica oznacza wszystkie jej działy", "zucie" in quizGroups(content, listOf("glowa")) && "bark" !in quizGroups(content, listOf("glowa")))
        for (g in content.groups) {
            val possible = content.muscles.filter { it.group == g.id }.size
            val quiz = QuizGenerator(content, Random(1)).generate(setOf(g.id))
            assertTrue("${g.id}: ${quiz.size}", quiz.size == 10 || possible < 4 && quiz.size >= 2 * possible)
            assertTrue(quiz.all { it.muscle.group == g.id })
            assertEquals(quiz.size, quiz.map { it.muscle.id to it.kind }.toSet().size)
        }
    }
}
