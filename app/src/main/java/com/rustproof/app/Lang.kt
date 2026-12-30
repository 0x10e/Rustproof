package com.rustproof.app

import android.content.res.Resources
import android.util.Log
import kotlinx.serialization.json.Json
import java.util.Locale

enum class Language(private val tr: String) { SYSTEM("Telefona uy"), TR("Türkçe"), EN("English"); val label get() = tx(tr) }

/**
 * Arayüzün dili. Kaynak dil Türkçedir ve kayıtlar her zaman Türkçe adlarla durur; İngilizce yalnızca gösterirken devreye girer.
 * Karşılıklar tools/dil/en.txt dosyasında, web sürümüyle ortaktır.
 */
object Lang {
    private val dict: Map<String, String> by lazy {
        runCatching { Json.decodeFromString<Map<String, String>>(App.ctx.assets.open("en.json").use { it.readBytes().decodeToString() }) }.onFailure { Log.e("Rustproof", "Sözlük okunamadı", it) }.getOrDefault(emptyMap())
    }
    val TURKISH: Locale = Locale.forLanguageTag("tr-TR")
    val en: Boolean get() = when (Store.state.settings.lang) { Language.TR -> false; Language.EN -> true; Language.SYSTEM -> Resources.getSystem().configuration.locales[0].language != "tr" }
    val locale: Locale get() = if (en) Locale.US else TURKISH

    private val SLOT = Regex("\\{(\\d)(?:\\|([^|}]*)\\|([^}]*))?\\}")
    /** {0} yerine değer, {0|set|sets} yerine değer 1 ise ilk, değilse ikinci yazım gelir. */
    fun text(key: String, args: Array<out Any?>): String {
        val k = key.trim(); val s = if (en) key.replace(k, dict[k] ?: k) else key
        return if (args.isEmpty()) s else SLOT.replace(s) { m -> val v = args[m.groupValues[1].toInt()].toString(); if (m.groups[2] == null) v else m.groupValues[if (v == "1") 2 else 3] }
    }
    fun has(key: String) = key in dict

    private val LETTER = Regex("^(.+) ([A-G])$")
    private val days by lazy { Builder.data.tur.flatMap { t -> t.gun.values.flatten() }.flatMap { it.ad.split(" + ") }.map { LETTER.find(it)?.groupValues?.get(1) ?: it }.toSet() + Library.names.values + NEW_DAY }
    /** Antrenmanın gösterilen adı. Yalnızca uygulamanın kendi verdiği adlar çevrilir, elle yazılan ad olduğu gibi kalır. */
    fun day(name: String): String = if (!en) name else name.split(" + ").joinToString(" + ") { p ->
        val m = LETTER.find(p); if (p in days) tx(p) else if (m != null && m.groupValues[1] in days) tx(m.groupValues[1]) + " " + m.groupValues[2] else p
    }
}

fun tx(key: String, vararg args: Any?): String = Lang.text(key, args)
/** Hareketin gösterilen adı. Kütüphanede olmayan, elle yazılmış ad olduğu gibi kalır. */
fun moveName(name: String): String = if (Lang.en) Library.find(name)?.e ?: name else name
val Workout.title get() = Lang.day(name)
val Record.title get() = Lang.day(name)
val Exercise.title get() = moveName(name)
