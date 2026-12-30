package com.rustproof.app

import android.app.Application
import android.content.Context
import android.util.AtomicFile
import android.util.Log
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.decodeFromJsonElement
import kotlinx.serialization.json.jsonObject
import java.io.File
import java.time.LocalDate

class App : Application() {
    companion object { lateinit var ctx: Context private set }

    override fun onCreate() {
        super.onCreate()
        ctx = this
        Store.init(this)
        Reminders.createChannels(this)
        Fx.init(this)
        Library.warm()
    }
}

/** Tek veri kaynağı. Ekran da bildirim alıcısı da aynı süreçte, ana iş parçacığında buradan okur ve yazar. */
object Store {
    private val json = Json { ignoreUnknownKeys = true; encodeDefaults = true }
    private lateinit var app: Context
    private lateinit var file: AtomicFile
    private lateinit var backup: File

    var state by mutableStateOf(AppState())
        private set
    var today by mutableStateOf(LocalDate.now().toString())
        private set

    /** Dil seçeneği gelmeden önceki kayıtlar Türkçe kullanılıyordu, telefon başka dilde olsa da öyle kalır. */
    private fun read(text: String): AppState {
        val old = json.parseToJsonElement(text).jsonObject
        val s = json.decodeFromJsonElement<AppState>(old)
        return if (old["settings"]?.jsonObject?.containsKey("lang") == false) s.copy(settings = s.settings.copy(lang = Language.TR)) else s
    }

    fun init(ctx: Context) {
        app = ctx.applicationContext
        file = AtomicFile(File(app.filesDir, "state.json"))
        backup = File(app.filesDir, "before-sample.json")
        state = AppState()
        if (file.baseFile.exists()) {
            try {
                state = read(file.readFully().decodeToString()).upgrade()
            } catch (e: Exception) {
                // Bozuk dosyanın üstüne yazma, kenara al.
                Log.e("Rustproof", "Kayıt okunamadı", e)
                file.baseFile.copyTo(File(app.filesDir, "state-broken.json"), overwrite = true)
            }
        }
        refreshDay()
    }

    fun refreshDay() {
        val now = LocalDate.now().toString()
        val last = state.last
        if (last.isNotEmpty() && now > last && state.running(System.currentTimeMillis())) {
            today = last
            return
        }
        today = now
        if (last != now) update { it.roll(now) }
    }

    fun update(change: (AppState) -> AppState) {
        val next = change(state)
        if (next == state) return
        state = next
        val out = file.startWrite()
        try {
            out.write(json.encodeToString(AppState.serializer(), next).encodeToByteArray())
            file.finishWrite(out)
        } catch (e: Exception) {
            file.failWrite(out)
            Log.e("Rustproof", "Kayıt yazılamadı", e)
        }
        Reminders.schedule(app)
    }

    fun loadSample() {
        if (!state.sample) backup.writeText(json.encodeToString(AppState.serializer(), state))
        update { Plans.sample(today, it.settings) }
    }

    fun leaveSample() = update {
        val old = if (backup.exists()) runCatching { read(backup.readText()) }.getOrNull() else null
        (old ?: AppState()).copy(settings = it.settings.copy(goalKg = old?.settings?.goalKg), rest = null).roll(today)
    }

    fun export(): String = json.encodeToString(AppState.serializer(), state)
    fun import(text: String): Boolean {
        // Bütün alanların varsayılanı var; imzası olmayan bir dosya boş kayıt gibi açılıp her şeyi silerdi.
        val s = runCatching { json.parseToJsonElement(text).jsonObject.takeIf { "last" in it && "program" in it && "history" in it }?.let { read(text) } }.getOrNull() ?: return false
        update { s.upgrade().copy(rest = null).roll(today) }
        return true
    }
}
