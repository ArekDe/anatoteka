package io.github.arekde.anatoteka.quiz

import io.github.arekde.anatoteka.data.Content
import io.github.arekde.anatoteka.data.Muscle
import io.github.arekde.anatoteka.study.CardKind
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
            .shuffled(random).sortedBy { if (it.group == m.group) 0 else if (content.region(it) == content.region(m)) 1 else 2 }
        val wrong = when (kind) {
            CardKind.NERVE -> {
                // Najpierw nerwy z tej samej okolicy: nerw twarzowy przy mięśniu łydki zdradzałby odpowiedź.
                val near = content.muscles.filter { content.region(it) == content.region(m) }.flatMap { it.nerves }.toSet()
                content.nerves.keys.filter { n -> n !in m.nerves && m.nerves.none { content.isWiderNerve(it, n) || content.isWiderNerve(n, it) } }
                    .shuffled(random).sortedBy { it !in near }.map(content.nerves::getValue)
            }
            else -> others.mapNotNull { answer(it, kind) }
        }.distinct().filter { it != answer }.take(3)
        if (wrong.size < 3) return null
        val options = (wrong + answer).shuffled(random)
        val image = if (kind == CardKind.IMAGE) content.mainImage(m.id) ?: return null else null
        return Question(m, kind, image, options, options.indexOf(answer))
    }

    private fun answer(m: Muscle, kind: CardKind): String? = when (kind) {
        CardKind.IMAGE -> m.name.takeIf { m.imageNote.isEmpty() }
        // Bez nazwy części („głowa długa: …”), bo zdradzałaby, o który mięsień chodzi.
        CardKind.ORIGIN -> m.origin.joinToString("; ") { it.place }
        CardKind.INSERTION -> m.insertion.joinToString("; ") { it.place }
        // Przy podwójnym unerwieniu jedna odpowiedź byłaby tylko częściowo prawdziwa.
        CardKind.NERVE -> m.nerves.singleOrNull()?.let(content.nerves::getValue)
        CardKind.FUNCTION -> content.functions.getValue(m.functions.first())
    }

    /** Czy odpowiedź [other] byłaby prawdziwa (choćby częściowo) także dla [m]? */
    fun conflicts(m: Muscle, other: Muscle, kind: CardKind): Boolean = when (kind) {
        CardKind.ORIGIN -> m.originSites.any { it in other.originSites }
        CardKind.INSERTION -> m.insertionSites.any { it in other.insertionSites }
        CardKind.FUNCTION -> m.functions.any { content.areRelated(it, other.functions.first()) }
        CardKind.IMAGE, CardKind.NERVE -> false
    }
}
