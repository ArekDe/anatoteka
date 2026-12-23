package io.github.arekde.anatoteka

import android.content.Context
import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import io.github.arekde.anatoteka.data.AnatotekaDb
import io.github.arekde.anatoteka.srs.Fsrs
import io.github.arekde.anatoteka.srs.Rating
import java.time.LocalDateTime
import java.time.ZoneId
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.flow.filterNotNull
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.test.UnconfinedTestDispatcher
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.setMain
import kotlinx.coroutines.withTimeout
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

/** Cała ścieżka z prawdziwą bazą: nauka, limit nowych fiszek, następny dzień, quiz. */
@OptIn(ExperimentalCoroutinesApi::class)
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35])
class AppFlowTest {
    private val zone = ZoneId.of("Europe/Warsaw")
    private var now = LocalDateTime.parse("2026-12-23T20:00").atZone(zone).toInstant().toEpochMilli()
    private lateinit var db: AnatotekaDb
    private lateinit var vm: AppViewModel

    @Before
    fun setUp() {
        Dispatchers.setMain(UnconfinedTestDispatcher())
        val context = ApplicationProvider.getApplicationContext<Context>()
        db = Room.inMemoryDatabaseBuilder(context, AnatotekaDb::class.java).allowMainThreadQueries().build()
        vm = AppViewModel(testContent(), db.dao(), Settings(context).apply { newPerDay = 5 }, { now }, zone, Fsrs(fuzz = null))
    }

    @After
    fun tearDown() {
        db.close()
        Dispatchers.resetMain()
    }

    private fun <T> wait(block: suspend () -> T): T = runBlocking { withTimeout(5_000) { block() } }
    private fun card() = wait { vm.study.filterNotNull().first { it.card != null || it.finished } }

    private fun studyAll(rating: Rating): Int {
        var n = 0
        while (!card().finished) {
            vm.reveal()
            vm.rate(rating)
            n++
            now += 20_000
            check(n < 200)
        }
        return n
    }

    @Test
    fun `nauka przez dwa dni`() {
        vm.startStudy("bark")
        assertEquals("naramienny", card().card!!.muscle.id)
        // 5 nowych fiszek, każda „Dobrze” dwa razy: krok 1 min, krok 10 min i koniec
        assertEquals(10, studyAll(Rating.GOOD))
        val reviews = wait { db.dao().reviews().first() }
        assertEquals(5, reviews.count { it.wasNew })

        vm.startStudy("bark")
        assertTrue("limit na dziś wyczerpany", card().finished)

        now += 12 * 3_600_000L // rano następnego dnia
        vm.startStudy(null)
        studyAll(Rating.EASY)
        vm.onResume()
        val d = wait { vm.dashboard.filterNotNull().first { it.all.seen == 10 } }
        assertEquals(2, d.streak)
        assertEquals(0, d.all.new)
    }

    @Test
    fun `ocena bez odslaniania i podwojne stukniecie nic nie psuja`() {
        vm.startStudy(null)
        card()
        vm.rate(Rating.GOOD)
        assertEquals(0, wait { db.dao().reviews().first() }.size)
        vm.reveal()
        vm.rate(Rating.GOOD)
        vm.rate(Rating.GOOD)
        card()
        assertEquals(1, wait { db.dao().reviews().first() }.size)
    }

    @Test
    fun `quiz zapisuje pierwsza odpowiedz`() {
        vm.startQuiz(setOf("bark"))
        repeat(10) {
            val q = vm.quiz.value!!.current!!
            vm.nextQuestion() // bez odpowiedzi nie da się przejść dalej
            assertEquals(it, vm.quiz.value!!.index)
            vm.answer(if (it < 7) q.correct else (q.correct + 1) % 4)
            vm.answer(q.correct)
            vm.nextQuestion()
        }
        assertTrue(vm.quiz.value!!.finished)
        val saved = wait { db.dao().quizAnswers().first { it.size == 10 } }
        assertEquals(7, saved.count { it.correct })
        assertEquals(70, wait { vm.dashboard.filterNotNull().first { it.weakest.isNotEmpty() } }.weakest.single().percent)
    }
}
