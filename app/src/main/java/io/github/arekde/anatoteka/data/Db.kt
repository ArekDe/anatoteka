package io.github.arekde.anatoteka.data

import androidx.room.Dao
import androidx.room.Database
import androidx.room.Entity
import androidx.room.Insert
import androidx.room.PrimaryKey
import androidx.room.Query
import androidx.room.RoomDatabase
import androidx.room.Transaction
import androidx.room.Upsert
import io.github.arekde.anatoteka.srs.SrsCard
import io.github.arekde.anatoteka.srs.SrsState
import kotlinx.coroutines.flow.Flow

@Entity(tableName = "card")
data class CardEntity(
    @PrimaryKey val id: String,
    val state: String,
    val step: Int?,
    val stability: Double?,
    val difficulty: Double?,
    val due: Long,
    val lastReview: Long?,
) {
    fun toSrs() = SrsCard(SrsState.valueOf(state), step, stability, difficulty, due, lastReview)
}

fun SrsCard.toEntity(id: String) = CardEntity(id, state.name, step, stability, difficulty, due, lastReview)

/** Jedna ocena fiszki; [wasNew] oznacza pierwszy kontakt z fiszką i liczy się do dziennego limitu. */
@Entity(tableName = "review")
data class ReviewEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val cardId: String,
    val rating: Int,
    val wasNew: Boolean,
    val at: Long,
)

@Entity(tableName = "quiz_answer")
data class QuizAnswerEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val muscleId: String,
    val kind: String,
    val correct: Boolean,
    val at: Long,
)

@Dao
interface AnatotekaDao {
    @Query("SELECT * FROM card") fun cards(): Flow<List<CardEntity>>
    @Query("SELECT * FROM review") fun reviews(): Flow<List<ReviewEntity>>
    @Query("SELECT * FROM quiz_answer") fun quizAnswers(): Flow<List<QuizAnswerEntity>>
    @Upsert suspend fun upsert(card: CardEntity)
    @Insert suspend fun insert(review: ReviewEntity)
    @Insert suspend fun insert(answer: QuizAnswerEntity)

    @Transaction
    suspend fun saveReview(card: CardEntity, review: ReviewEntity) {
        upsert(card)
        insert(review)
    }
}

@Database(entities = [CardEntity::class, ReviewEntity::class, QuizAnswerEntity::class], version = 1)
abstract class AnatotekaDb : RoomDatabase() {
    abstract fun dao(): AnatotekaDao
}
