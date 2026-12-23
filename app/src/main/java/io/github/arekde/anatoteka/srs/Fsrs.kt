package io.github.arekde.anatoteka.srs

import kotlin.math.exp
import kotlin.math.floor
import kotlin.math.max
import kotlin.math.min
import kotlin.math.pow
import kotlin.random.Random

enum class Rating(val value: Int) { AGAIN(1), HARD(2), GOOD(3), EASY(4) }
enum class SrsState { LEARNING, REVIEW, RELEARNING }

data class SrsCard(
    val state: SrsState = SrsState.LEARNING,
    val step: Int? = 0,
    val stability: Double? = null,
    val difficulty: Double? = null,
    val due: Long = 0,
    val lastReview: Long? = null,
)

/**
 * FSRS-6 z parametrami domyślnymi; port py-fsrs 6.3.4 (MIT, open-spaced-repetition).
 *
 * Różnica względem oryginału: liczbę dni od ostatniej powtórki podaje wywołujący. Dzięki temu
 * liczą się dni kalendarzowe i powtórka rano po wieczornej nauce to już „następny dzień”.
 */
class Fsrs(
    private val desiredRetention: Double = 0.9,
    private val learningSteps: List<Long> = listOf(MINUTE, 10 * MINUTE),
    private val relearningSteps: List<Long> = listOf(10 * MINUTE),
    private val maximumInterval: Int = 36_500,
    private val fuzz: Random? = Random.Default,
) {
    fun review(card: SrsCard, rating: Rating, now: Long, elapsedDays: Long?): SrsCard {
        val s = card.stability
        val d = card.difficulty
        val stability: Double
        val difficulty: Double
        if (s == null || d == null) {
            stability = max(W[rating.value - 1], STABILITY_MIN)
            difficulty = initialDifficulty(rating).coerceIn(1.0, 10.0)
        } else {
            stability = if (elapsedDays != null && elapsedDays < 1) shortTermStability(s, rating)
            else nextStability(d, s, retrievability(s, elapsedDays ?: 0), rating)
            difficulty = nextDifficulty(d, rating)
        }
        val (state, step, interval) = when (card.state) {
            SrsState.LEARNING -> stepped(SrsState.LEARNING, learningSteps, card.step ?: 0, rating, stability)
            SrsState.RELEARNING -> stepped(SrsState.RELEARNING, relearningSteps, card.step ?: 0, rating, stability)
            SrsState.REVIEW ->
                if (rating == Rating.AGAIN && relearningSteps.isNotEmpty())
                    Triple(SrsState.RELEARNING, 0, relearningSteps[0])
                else graduated(stability)
        }
        return SrsCard(state, step, stability, difficulty, now + interval, now)
    }

    fun retrievability(stability: Double, elapsedDays: Long): Double =
        (1 + FACTOR * max(0, elapsedDays) / stability).pow(DECAY)

    private fun stepped(state: SrsState, steps: List<Long>, step: Int, rating: Rating, stability: Double): Triple<SrsState, Int?, Long> {
        if (steps.isEmpty() || (step >= steps.size && rating != Rating.AGAIN)) return graduated(stability)
        return when (rating) {
            Rating.AGAIN -> Triple(state, 0, steps[0])
            Rating.HARD -> Triple(
                state, step,
                when {
                    step == 0 && steps.size == 1 -> steps[0] * 3 / 2
                    step == 0 -> (steps[0] + steps[1]) / 2
                    else -> steps[step]
                },
            )
            Rating.GOOD -> if (step + 1 == steps.size) graduated(stability) else Triple(state, step + 1, steps[step + 1])
            Rating.EASY -> graduated(stability)
        }
    }

    private fun graduated(stability: Double): Triple<SrsState, Int?, Long> =
        Triple(SrsState.REVIEW, null, fuzzed(intervalDays(stability)) * DAY)

    private fun intervalDays(stability: Double): Int =
        Math.rint(stability / FACTOR * (desiredRetention.pow(1 / DECAY) - 1)).coerceIn(1.0, maximumInterval.toDouble()).toInt()

    private fun fuzzed(days: Int): Int {
        if (fuzz == null || days < 2.5) return days
        var delta = 1.0
        for ((start, end, factor) in FUZZ) delta += factor * max(min(days.toDouble(), end) - start, 0.0)
        val hi = min(Math.rint(days + delta).toInt(), maximumInterval)
        val lo = min(max(2, Math.rint(days - delta).toInt()), hi)
        return min(floor(fuzz.nextDouble() * (hi - lo + 1)).toInt() + lo, maximumInterval)
    }

    private fun initialDifficulty(r: Rating) = W[4] - exp(W[5] * (r.value - 1)) + 1

    private fun nextDifficulty(d: Double, r: Rating): Double {
        val damped = d + (10.0 - d) * -(W[6] * (r.value - 3)) / 9.0
        return (W[7] * initialDifficulty(Rating.EASY) + (1 - W[7]) * damped).coerceIn(1.0, 10.0)
    }

    private fun shortTermStability(s: Double, r: Rating): Double {
        var inc = exp(W[17] * (r.value - 3 + W[18])) * s.pow(-W[19])
        if (r != Rating.AGAIN) inc = max(inc, 1.0)
        return max(s * inc, STABILITY_MIN)
    }

    private fun nextStability(d: Double, s: Double, r: Double, rating: Rating): Double = max(
        if (rating == Rating.AGAIN) min(
            W[11] * d.pow(-W[12]) * ((s + 1).pow(W[13]) - 1) * exp((1 - r) * W[14]),
            s / exp(W[17] * W[18]),
        ) else s * (1 + exp(W[8]) * (11 - d) * s.pow(-W[9]) * (exp((1 - r) * W[10]) - 1) *
            (if (rating == Rating.HARD) W[15] else 1.0) * (if (rating == Rating.EASY) W[16] else 1.0)),
        STABILITY_MIN,
    )

    companion object {
        const val MINUTE = 60_000L
        const val DAY = 86_400_000L
        private const val STABILITY_MIN = 0.001
        private val W = doubleArrayOf(
            0.212, 1.2931, 2.3065, 8.2956, 6.4133, 0.8334, 3.0194, 0.001, 1.8722, 0.1666, 0.796,
            1.4835, 0.0614, 0.2629, 1.6483, 0.6014, 1.8729, 0.5425, 0.0912, 0.0658, 0.1542,
        )
        private val DECAY = -W[20]
        private val FACTOR = 0.9.pow(1 / DECAY) - 1
        private val FUZZ = listOf(
            Triple(2.5, 7.0, 0.15), Triple(7.0, 20.0, 0.1), Triple(20.0, Double.POSITIVE_INFINITY, 0.05),
        )
    }
}
