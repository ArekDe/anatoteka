package io.github.arekde.anatoteka.study

import androidx.annotation.StringRes
import io.github.arekde.anatoteka.R
import io.github.arekde.anatoteka.data.Content
import io.github.arekde.anatoteka.data.Muscle
import io.github.arekde.anatoteka.srs.Fsrs
import io.github.arekde.anatoteka.srs.SrsCard
import io.github.arekde.anatoteka.srs.SrsState
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId
import java.time.temporal.ChronoUnit

/** Rodzaj pytania: fachowy termin i to samo pełnym zdaniem, o jeden mięsień albo o kilka. */
enum class CardKind(@param:StringRes val label: Int, @param:StringRes private val one: Int, @param:StringRes private val many: Int) {
    IMAGE(R.string.which_muscle, R.string.which_muscle, R.string.which_muscle),
    ORIGIN(R.string.origin, R.string.ask_origin, R.string.ask_origin_many),
    INSERTION(R.string.insertion, R.string.ask_insertion, R.string.ask_insertion_many),
    NERVE(R.string.innervation, R.string.ask_nerve, R.string.ask_nerve_many),
    FUNCTION(R.string.action, R.string.ask_action, R.string.ask_action_many);

    @StringRes fun question(m: Muscle): Int = if (m.many) many else one
}

data class Flashcard(val muscle: Muscle, val kind: CardKind) {
    val id = "${muscle.id}:${kind.name}"
}

fun Content.flashcards(group: String? = null): List<Flashcard> =
    muscles.filter { group == null || belongs(it, group) }
        .flatMap { m ->
            CardKind.entries.filter { it != CardKind.IMAGE || m.imageNote.isEmpty() }.map { Flashcard(m, it) }
        }

fun Long.toLocalDate(zone: ZoneId): LocalDate = Instant.ofEpochMilli(this).atZone(zone).toLocalDate()

fun daysBetween(from: Long, to: Long, zone: ZoneId): Long =
    ChronoUnit.DAYS.between(from.toLocalDate(zone), to.toLocalDate(zone))

fun endOfDay(now: Long, zone: ZoneId): Long =
    now.toLocalDate(zone).plusDays(1).atStartOfDay(zone).toInstant().toEpochMilli()

data class DeckCounts(val due: Int, val new: Int, val seen: Int, val mastered: Int, val total: Int)

/** Wybiera kolejną fiszkę: najpierw pilne kroki nauki, potem powtórki na dziś, potem nowe. */
class StudyPlanner(private val zone: ZoneId = ZoneId.systemDefault()) {

    fun next(cards: List<Flashcard>, states: Map<String, SrsCard>, now: Long, newLeft: Int): Flashcard? {
        val seen = cards.mapNotNull { c -> states[c.id]?.let { c to it } }
        val steps = seen.filter { it.second.state != SrsState.REVIEW }.sortedBy { it.second.due }
        steps.firstOrNull { it.second.due <= now }?.let { return it.first }
        seen.filter { isReviewDue(it.second, now) }.minByOrNull { it.second.due }?.let { return it.first }
        if (newLeft > 0) cards.firstOrNull { it.id !in states }?.let { return it }
        // Nic innego nie zostało: nie każemy czekać kilku minut na krok nauki.
        return steps.firstOrNull { it.second.due <= now + LEARN_AHEAD }?.first
    }

    fun counts(cards: List<Flashcard>, states: Map<String, SrsCard>, now: Long, newLeft: Int): DeckCounts {
        val seen = cards.mapNotNull { states[it.id] }
        return DeckCounts(
            due = seen.count { if (it.state == SrsState.REVIEW) isReviewDue(it, now) else it.due <= now + LEARN_AHEAD },
            new = minOf(newLeft, cards.size - seen.size).coerceAtLeast(0),
            seen = seen.size,
            mastered = seen.count { it.state == SrsState.REVIEW && (it.stability ?: 0.0) >= MASTERED_DAYS },
            total = cards.size,
        )
    }

    private fun isReviewDue(c: SrsCard, now: Long) = c.state == SrsState.REVIEW && c.due < endOfDay(now, zone)

    companion object {
        const val LEARN_AHEAD = 20 * Fsrs.MINUTE
        const val MASTERED_DAYS = 21.0
    }
}
