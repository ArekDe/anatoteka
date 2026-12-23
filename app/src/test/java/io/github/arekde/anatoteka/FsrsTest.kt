package io.github.arekde.anatoteka

import io.github.arekde.anatoteka.srs.Fsrs
import io.github.arekde.anatoteka.srs.Rating
import io.github.arekde.anatoteka.srs.SrsCard
import io.github.arekde.anatoteka.srs.SrsState
import kotlin.random.Random
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class FsrsTest {
    @Serializable
    private data class Step(val at: Long, val r: Int, val state: String, val step: Int?, val s: Double, val d: Double, val due: Long)

    /** 60 losowych historii nauki policzonych oryginalną biblioteką py-fsrs 6.3.4. */
    @Test
    fun `zgadza sie z biblioteka wzorcowa`() {
        val text = javaClass.getResource("/fsrs_wzorzec.json")!!.readText()
        val fsrs = Fsrs(fuzz = null)
        var checked = 0
        for (history in Json.decodeFromString<List<List<Step>>>(text)) {
            var card = SrsCard()
            for (e in history) {
                val days = card.lastReview?.let { (e.at - it) / Fsrs.DAY }
                card = fsrs.review(card, Rating.entries.first { it.value == e.r }, e.at, days)
                assertEquals(e.state, card.state.name)
                assertEquals(e.step, card.step)
                assertEquals(e.s, card.stability!!, 1e-6 * e.s)
                assertEquals(e.d, card.difficulty!!, 1e-6)
                assertEquals(e.due, card.due)
                checked++
            }
        }
        assertEquals(720, checked)
    }

    @Test
    fun `losowe przesuniecie zostaje blisko terminu`() {
        val card = SrsCard(SrsState.REVIEW, null, 30.0, 5.0, 0, 0)
        val exact = Fsrs(fuzz = null).review(card, Rating.GOOD, 30 * Fsrs.DAY, 30).due
        repeat(200) {
            val due = Fsrs(fuzz = Random(it)).review(card, Rating.GOOD, 30 * Fsrs.DAY, 30).due
            assertTrue(Math.abs(due - exact) <= 0.1 * exact)
        }
    }
}
