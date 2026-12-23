package io.github.arekde.fizjo

import io.github.arekde.fizjo.data.QuizAnswerEntity
import io.github.arekde.fizjo.srs.Fsrs
import io.github.arekde.fizjo.srs.SrsCard
import io.github.arekde.fizjo.srs.SrsState
import io.github.arekde.fizjo.study.Stats
import io.github.arekde.fizjo.study.StudyPlanner
import io.github.arekde.fizjo.study.daysBetween
import io.github.arekde.fizjo.study.flashcards
import io.github.arekde.fizjo.ui.intervalLabel
import io.github.arekde.fizjo.ui.plural
import java.time.LocalDate
import java.time.LocalDateTime
import java.time.ZoneId
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class StudyTest {
    private val zone = ZoneId.of("Europe/Warsaw")
    private val planner = StudyPlanner(zone)
    private val content = testContent()
    private val cards = content.flashcards("bark").take(4)
    private fun at(s: String) = LocalDateTime.parse(s).atZone(zone).toInstant().toEpochMilli()
    private val now = at("2026-12-23T08:00")
    private fun learning(due: Long) = SrsCard(SrsState.LEARNING, 0, 1.0, 5.0, due, now)
    private fun review(due: Long, s: Double = 5.0) = SrsCard(SrsState.REVIEW, null, s, 5.0, due, 0)

    @Test
    fun `kolejnosc nauka powtorki nowe`() {
        val (a, b, c, _) = cards
        val states = mutableMapOf(b.id to review(at("2026-12-23T21:00")), c.id to learning(now - 1))
        assertEquals(c, planner.next(cards, states, now, 5))
        states[c.id] = learning(now + 10 * Fsrs.MINUTE)
        assertEquals("powtórka z wieczora jest dostępna już rano", b, planner.next(cards, states, now, 5))
        states[b.id] = review(at("2026-12-24T07:00"))
        assertEquals(a, planner.next(cards, states, now, 5))
        assertEquals("bez nowych nie czekamy 10 minut", c, planner.next(cards, states, now, 0))
        states[c.id] = learning(now + 30 * Fsrs.MINUTE)
        assertNull(planner.next(cards, states, now, 0))
    }

    @Test
    fun `liczniki talii`() {
        val states = mapOf(cards[0].id to review(now, 30.0), cards[1].id to review(at("2026-12-30T08:00")))
        val c = planner.counts(cards, states, now, 1)
        assertEquals(listOf(1, 1, 2, 1, 4), listOf(c.due, c.new, c.seen, c.mastered, c.total))
    }

    @Test
    fun `dni licza sie wedlug kalendarza`() {
        assertEquals(1, daysBetween(at("2026-12-22T23:30"), at("2026-12-23T06:00"), zone))
        assertEquals("zmiana czasu", 1, daysBetween(at("2026-03-28T12:00"), at("2026-03-29T12:00"), zone))
    }

    @Test
    fun `seria dni`() {
        val today = LocalDate.of(2026, 12, 23)
        assertEquals(0, Stats.streak(emptySet(), today))
        assertEquals(2, Stats.streak(setOf(today.minusDays(1), today.minusDays(2)), today))
        assertEquals(3, Stats.streak((0L..2L).map(today::minusDays).toSet(), today))
        assertEquals(0, Stats.streak(setOf(today.minusDays(2)), today))
    }

    @Test
    fun `najslabszy dzial jest pierwszy`() {
        fun a(id: String, ok: Boolean) = QuizAnswerEntity(muscleId = id, kind = "NERVE", correct = ok, at = now)
        val answers = List(5) { a("naramienny", it < 4) } + List(5) { a("odwracacz", it < 1) } + a("ramienny", false)
        assertEquals(listOf("przedramie_tyl" to 20, "bark" to 80), Stats.weakest(content, emptyList(), answers).map { it.group to it.percent })
    }

    @Test
    fun `polskie odmiany`() {
        assertEquals(
            listOf("1 fiszka", "3 fiszki", "5 fiszek", "12 fiszek", "22 fiszki"),
            listOf(1, 3, 5, 12, 22).map { plural(it, "fiszka", "fiszki", "fiszek") },
        )
        assertEquals(listOf("1 min", "10 min", "1 dzień", "8 dni", "2 mies."), listOf(60_000L, 600_000, Fsrs.DAY, 8 * Fsrs.DAY, 61 * Fsrs.DAY).map(::intervalLabel))
    }
}
