package io.github.arekde.anatoteka

import android.app.Application
import androidx.room.Room
import io.github.arekde.anatoteka.data.AnatotekaDao
import io.github.arekde.anatoteka.data.AnatotekaDb
import io.github.arekde.anatoteka.data.Content

class AnatotekaApp : Application() {
    val dao: AnatotekaDao by lazy { Room.databaseBuilder(this, AnatotekaDb::class.java, "anatoteka.db").build().dao() }
    val settings: Settings by lazy { Settings(this) }

    private var loaded: Pair<String, Content>? = null

    /** Treść w jednym języku. Po jego zmianie poprzednia przestaje być potrzebna. */
    fun content(language: String): Content =
        loaded?.takeIf { it.first == language }?.second ?: Content.load(this, language).also { loaded = language to it }
}
