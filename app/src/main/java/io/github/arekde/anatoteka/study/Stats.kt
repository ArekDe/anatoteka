package io.github.arekde.anatoteka.study

import io.github.arekde.anatoteka.data.Content
import io.github.arekde.anatoteka.data.QuizAnswerEntity
import io.github.arekde.anatoteka.data.ReviewEntity
import java.time.LocalDate
import java.time.ZoneId

data class GroupScore(val group: String, val correct: Int, val total: Int) {
    val percent get() = correct * 100 / total
}

object Stats {
    /** Dni nauki z rzędu. Seria trwa, dopóki nie minie cały dzień bez nauki. */
    fun streak(days: Set<LocalDate>, today: LocalDate): Int {
        var d = if (today in days) today else today.minusDays(1)
        var n = 0
        while (d in days) { n++; d = d.minusDays(1) }
        return n
    }

    fun studyDays(reviews: List<ReviewEntity>, answers: List<QuizAnswerEntity>, zone: ZoneId): Set<LocalDate> =
        (reviews.map { it.at } + answers.map { it.at }).mapTo(HashSet()) { it.toLocalDate(zone) }

    /**
     * Działy od najsłabszego. Pierwszy kontakt z fiszką się nie liczy (nikt nie zna jeszcze odpowiedzi),
     * a dział potrzebuje [minAnswers] odpowiedzi, żeby wynik cokolwiek znaczył.
     */
    fun weakest(content: Content, reviews: List<ReviewEntity>, answers: List<QuizAnswerEntity>, minAnswers: Int = 5): List<GroupScore> {
        val results = reviews.filter { !it.wasNew }.map { it.cardId.substringBefore(':') to (it.rating > 1) } +
            answers.map { it.muscleId to it.correct }
        return results.mapNotNull { (id, ok) -> content.muscle(id)?.let { it.group to ok } }
            .groupBy({ it.first }, { it.second })
            .filterValues { it.size >= minAnswers }
            .map { (g, r) -> GroupScore(g, r.count { it }, r.size) }
            .sortedBy { it.correct.toDouble() / it.total }
    }
}
