package io.github.arekde.anatoteka

import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.initializer
import androidx.lifecycle.viewmodel.viewModelFactory
import io.github.arekde.anatoteka.data.AnatotekaDao
import io.github.arekde.anatoteka.data.Content
import io.github.arekde.anatoteka.data.QuizAnswerEntity
import io.github.arekde.anatoteka.data.ReviewEntity
import io.github.arekde.anatoteka.data.toEntity
import io.github.arekde.anatoteka.quiz.Question
import io.github.arekde.anatoteka.quiz.QuizGenerator
import io.github.arekde.anatoteka.srs.Fsrs
import io.github.arekde.anatoteka.srs.Rating
import io.github.arekde.anatoteka.srs.SrsCard
import io.github.arekde.anatoteka.study.DeckCounts
import io.github.arekde.anatoteka.study.Flashcard
import io.github.arekde.anatoteka.study.GroupScore
import io.github.arekde.anatoteka.study.Stats
import io.github.arekde.anatoteka.study.StudyPlanner
import io.github.arekde.anatoteka.study.daysBetween
import io.github.arekde.anatoteka.study.flashcards
import io.github.arekde.anatoteka.study.toLocalDate
import io.github.arekde.anatoteka.three.Variant
import java.time.ZoneId
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch

data class DashboardState(
    val all: DeckCounts,
    val groups: Map<String, DeckCounts>,
    val streak: Int,
    val reviewsToday: Int,
    val weakest: List<GroupScore>,
    val newPerDay: Int,
)

data class StudyState(
    val group: String?,
    val card: Flashcard? = null,
    val revealed: Boolean = false,
    /** Wynik każdej możliwej oceny, policzony raz: przycisk pokazuje dokładnie to, co zapisze. */
    val outcomes: Map<Rating, SrsCard> = emptyMap(),
    val shownAt: Long = 0,
    val remaining: DeckCounts? = null,
    val done: Int = 0,
    val finished: Boolean = false,
)

data class QuizState(
    val questions: List<Question>,
    val index: Int = 0,
    val chosen: Int? = null,
    val answers: List<Boolean> = emptyList(),
) {
    val finished get() = index >= questions.size
    val current get() = questions.getOrNull(index)
}

class AppViewModel(
    val content: Content,
    private val dao: AnatotekaDao,
    private val settings: Settings,
    private val now: () -> Long = System::currentTimeMillis,
    private val zone: ZoneId = ZoneId.systemDefault(),
    private val fsrs: Fsrs = Fsrs(),
    private val quizzes: QuizGenerator = QuizGenerator(content),
) : ViewModel() {
    private val planner = StudyPlanner(zone)
    private val allCards = content.flashcards()
    private val _newPerDay = MutableStateFlow(settings.newPerDay)
    val newPerDay: StateFlow<Int> = _newPerDay
    private val refresh = MutableStateFlow(0)

    val dashboard: StateFlow<DashboardState?> =
        combine(dao.cards(), dao.reviews(), dao.quizAnswers(), _newPerDay, refresh) { cards, reviews, answers, perDay, _ ->
            val t = now()
            val states = cards.associate { it.id to it.toSrs() }
            val left = newLeft(reviews, perDay, t)
            DashboardState(
                all = planner.counts(allCards, states, t, left),
                groups = (content.regions + content.groups).associate { it.id to planner.counts(content.flashcards(it.id), states, t, left) },
                streak = Stats.streak(Stats.studyDays(reviews, answers, zone), t.toLocalDate(zone)),
                reviewsToday = reviews.count { it.at.toLocalDate(zone) == t.toLocalDate(zone) },
                weakest = Stats.weakest(content, reviews, answers),
                newPerDay = perDay,
            )
        }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), null)

    private val _study = MutableStateFlow<StudyState?>(null)
    val study: StateFlow<StudyState?> = _study
    private val _quiz = MutableStateFlow<QuizState?>(null)
    val quiz: StateFlow<QuizState?> = _quiz

    /** Po powrocie do aplikacji mógł się zacząć nowy dzień. */
    fun onResume() { refresh.value++ }

    fun setNewPerDay(n: Int) {
        settings.newPerDay = n
        _newPerDay.value = n
    }

    /** Pusty, gdy ma być ten sam co w telefonie. */
    val language: String get() = settings.language

    private val _variant = MutableStateFlow(settings.variant)
    val variant: StateFlow<Variant> = _variant

    fun setVariant(v: Variant) {
        settings.variant = v
        _variant.value = v
    }

    private fun newLeft(reviews: List<ReviewEntity>, perDay: Int, t: Long): Int =
        (perDay - reviews.count { it.wasNew && it.at.toLocalDate(zone) == t.toLocalDate(zone) }).coerceAtLeast(0)

    // ---------- fiszki
    fun startStudy(group: String?) {
        _study.value = StudyState(group)
        viewModelScope.launch { nextCard() }
    }

    fun reveal() {
        _study.value = _study.value?.copy(revealed = true)
    }

    fun rate(rating: Rating) {
        val s = _study.value ?: return
        val card = s.card ?: return
        val outcome = s.outcomes[rating] ?: return
        if (!s.revealed) return
        // Od razu chowamy fiszkę, żeby podwójne stuknięcie nie zapisało dwóch ocen.
        _study.value = s.copy(card = null, revealed = false, done = s.done + 1)
        viewModelScope.launch {
            val wasNew = dao.cards().first().none { it.id == card.id }
            dao.saveReview(outcome.toEntity(card.id), ReviewEntity(cardId = card.id, rating = rating.value, wasNew = wasNew, at = s.shownAt))
            nextCard()
        }
    }

    private suspend fun nextCard() {
        val t = now()
        val states = dao.cards().first().associate { it.id to it.toSrs() }
        val left = newLeft(dao.reviews().first(), _newPerDay.value, t)
        val group = _study.value?.group
        val cards = if (group == null) allCards else content.flashcards(group)
        val card = planner.next(cards, states, t, left)
        val state = card?.let { states[it.id] } ?: SrsCard()
        val elapsed = state.lastReview?.let { daysBetween(it, t, zone) }
        _study.value = _study.value?.copy(
            card = card,
            revealed = false,
            outcomes = if (card == null) emptyMap() else Rating.entries.associateWith { fsrs.review(state, it, t, elapsed) },
            shownAt = t,
            remaining = planner.counts(cards, states, t, left),
            finished = card == null,
        )
    }

    // ---------- quiz
    fun startQuiz(groups: Set<String>) {
        _quiz.value = QuizState(quizzes.generate(groups))
    }

    fun answer(option: Int) {
        val q = _quiz.value ?: return
        val question = q.current ?: return
        if (q.chosen != null) return
        val ok = option == question.correct
        _quiz.value = q.copy(chosen = option, answers = q.answers + ok)
        viewModelScope.launch {
            dao.insert(QuizAnswerEntity(muscleId = question.muscle.id, kind = question.kind.name, correct = ok, at = now()))
        }
    }

    fun nextQuestion() {
        val q = _quiz.value ?: return
        if (q.chosen != null) _quiz.value = q.copy(index = q.index + 1, chosen = null)
    }

    companion object {
        fun factory(language: String): ViewModelProvider.Factory = viewModelFactory {
            initializer {
                val app = this[ViewModelProvider.AndroidViewModelFactory.APPLICATION_KEY] as AnatotekaApp
                AppViewModel(app.content(language), app.dao, app.settings)
            }
        }
    }
}
