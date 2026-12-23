package io.github.arekde.fizjo

import io.github.arekde.fizjo.data.Content
import io.github.arekde.fizjo.quiz.QuizGenerator
import io.github.arekde.fizjo.study.CardKind
import io.github.arekde.fizjo.study.flashcards
import java.io.File
import kotlin.random.Random
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Test

val assets = File("src/main/assets")
fun testContent() = Content.parse(File(assets, "tresc.json").readText(), File(assets, "ilustracje.json").readText())

class ContentTest {
    private val content = testContent()

    @Test
    fun `kazdy miesien ma rysunek i miniature`() {
        assertEquals(49, content.muscles.size)
        for (m in content.muscles) {
            assertNotNull(m.id, content.mainImage(m.id))
            assertTrue(m.id, File(assets, "mini/${m.id}.webp").exists())
            content.illustrations(m.id).forEach { assertTrue(it.file, File(assets, it.file).exists()) }
        }
    }

    @Test
    fun `fiszki maja unikalne id`() {
        val ids = content.flashcards().map { it.id }
        assertEquals(ids.size, ids.toSet().size)
        assertEquals(49 * 5 - content.muscles.count { it.imageNote.isNotEmpty() }, ids.size)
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
                        CardKind.FUNCTION -> text in content.functionTexts(m)
                        CardKind.NERVE -> text in m.nerves.map(content.nerves::getValue)
                        CardKind.IMAGE -> text == m.pl
                        CardKind.ORIGIN, CardKind.INSERTION -> {
                            val mine = (if (kind == CardKind.ORIGIN) m.origin else m.insertion).map { it.substringAfter(": ") }
                            text.split("; ").any { it in mine }
                        }
                    }
                    assertFalse("${m.id} $kind: „$text” też jest prawdziwe", truthful)
                }
            }
        }
        assertTrue(asked > 5000)
    }

    @Test
    fun `quiz ma dziesiec pytan z wybranych dzialow`() {
        for (g in content.groups) {
            val quiz = QuizGenerator(content, Random(1)).generate(setOf(g.id))
            assertEquals(g.id, 10, quiz.size)
            assertTrue(quiz.all { it.muscle.group == g.id })
            assertEquals(quiz.size, quiz.map { it.muscle.id to it.kind }.toSet().size)
        }
    }
}
