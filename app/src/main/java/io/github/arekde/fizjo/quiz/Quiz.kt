package io.github.arekde.fizjo.quiz

import io.github.arekde.fizjo.data.Content
import io.github.arekde.fizjo.data.Muscle
import io.github.arekde.fizjo.study.CardKind
import kotlin.random.Random

data class Question(
    val muscle: Muscle,
    val kind: CardKind,
    val image: String?,
    val options: List<String>,
    val correct: Int,
)

/** Układa pytania tak, żeby dokładnie jedna odpowiedź była prawdziwa. */
class QuizGenerator(private val content: Content, private val random: Random = Random.Default) {

    fun generate(groups: Set<String>, count: Int = 10): List<Question> {
        val pool = content.muscles.filter { it.group in groups }
        val result = mutableListOf<Question>()
        // Każdy mięsień pojawia się raz, zanim którykolwiek się powtórzy, za każdym razem z innym pytaniem.
        val kinds = pool.associateWith { CardKind.entries.shuffled(random).toMutableList() }
        while (result.size < count && kinds.values.any { it.isNotEmpty() }) {
            for (m in pool.shuffled(random)) {
                val left = kinds.getValue(m)
                var q: Question? = null
                while (q == null && left.isNotEmpty()) q = question(m, left.removeAt(0))
                if (q != null) result += q
                if (result.size == count) break
            }
        }
        return result
    }

    fun question(m: Muscle, kind: CardKind): Question? {
        val answer = answer(m, kind) ?: return null
        // Najpierw sąsiedzi z tej samej grupy: takie pomyłki są najbardziej prawdopodobne.
        val others = content.muscles.filter { it.id != m.id && !conflicts(m, it, kind) }
            .shuffled(random).sortedBy { it.group != m.group }
        val wrong = when (kind) {
            CardKind.NERVE -> content.nerves.filterKeys { it !in m.nerves }.values.shuffled(random)
            else -> others.mapNotNull { answer(it, kind) }
        }.distinct().filter { it != answer }.take(3)
        if (wrong.size < 3) return null
        val options = (wrong + answer).shuffled(random)
        val image = if (kind == CardKind.IMAGE) content.mainImage(m.id) ?: return null else null
        return Question(m, kind, image, options, options.indexOf(answer))
    }

    private fun answer(m: Muscle, kind: CardKind): String? = when (kind) {
        CardKind.IMAGE -> m.pl.takeIf { m.imageNote.isEmpty() }
        CardKind.ORIGIN -> m.origin.joinToString("; ", transform = ::withoutPartName)
        CardKind.INSERTION -> m.insertion.joinToString("; ", transform = ::withoutPartName)
        // Przy podwójnym unerwieniu jedna odpowiedź byłaby tylko częściowo prawdziwa.
        CardKind.NERVE -> m.nerves.singleOrNull()?.let(content.nerves::getValue)
        CardKind.FUNCTION -> content.functions.getValue(m.functions.first())
    }

    /** Czy odpowiedź [other] byłaby prawdziwa (choćby częściowo) także dla [m]? */
    fun conflicts(m: Muscle, other: Muscle, kind: CardKind): Boolean = when (kind) {
        CardKind.ORIGIN -> m.originSites.any { it in other.originSites }
        CardKind.INSERTION -> m.insertionSites.any { it in other.insertionSites }
        CardKind.FUNCTION -> other.functions.first() in m.functions
        CardKind.IMAGE, CardKind.NERVE -> false
    }

    /** „głowa długa: guzek…” → „guzek…”: nazwa części zdradzałaby, o który mięsień chodzi. */
    private fun withoutPartName(s: String) = s.replace(Regex("^(głowa|część) [^:]+: "), "")
}
