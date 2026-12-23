package io.github.arekde.fizjo

import android.app.Application
import android.content.Context
import androidx.room.Room
import io.github.arekde.fizjo.data.Content
import io.github.arekde.fizjo.data.FizjoDao
import io.github.arekde.fizjo.data.FizjoDb

class FizjoApp : Application() {
    val content: Content by lazy { Content.load(this) }
    val dao: FizjoDao by lazy { Room.databaseBuilder(this, FizjoDb::class.java, "fizjo.db").build().dao() }
    val settings: Settings by lazy { Settings(this) }
}

class Settings(context: Context) {
    private val prefs = context.getSharedPreferences("ustawienia", Context.MODE_PRIVATE)
    var newPerDay: Int
        get() = prefs.getInt("nowe_dziennie", 15)
        set(value) = prefs.edit().putInt("nowe_dziennie", value).apply()
}
