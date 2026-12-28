package com.rustproof.app

import android.util.Log
import kotlinx.serialization.Serializable
import kotlinx.serialization.builtins.ListSerializer
import kotlinx.serialization.json.Json
import java.util.Locale

/** Bir hareket. Alan adları tools/library/build.py çıktısıyla aynı: ad, İngilizcesi, kas, yardımcı kaslar, ekipman, birim, adımlar, dikkat, çizim. */
@Serializable
class Move(val a: String, val e: String, val k: String, val y: List<String>, val q: String, val u: String, val s: List<String>, val d: String, val c: String? = null)

object Library {
    private val json = Json { ignoreUnknownKeys = true }
    private val tr = Locale.forLanguageTag("tr-TR")
    private fun key(s: String) = s.trim().lowercase(tr)
    private fun read(name: String) = App.ctx.assets.open(name).use { it.readBytes().decodeToString() }

    val all: List<Move> by lazy { runCatching { json.decodeFromString(ListSerializer(Move.serializer()), read("hareketler.json")) }.onFailure { e -> runCatching { Log.e("Rustproof", "Kütüphane okunamadı", e) } }.getOrDefault(emptyList()) }
    private val index by lazy { all.withIndex().associate { (i, m) -> key(m.a) to i } }
    private val searchable by lazy { all.map { fold("${it.a} ${it.e} ${muscles[it.k]} ${it.q}") } }

    /** Listelerin sırası da bu. */
    val muscles = linkedMapOf("gogus" to "Göğüs", "sirt" to "Sırt", "omuz" to "Omuz", "trapez" to "Trapez", "biceps" to "Biceps", "triceps" to "Triceps", "onkol" to "Ön kol", "karin" to "Karın", "bel" to "Bel", "kalca" to "Kalça", "onbacak" to "Ön bacak", "arkabacak" to "Arka bacak", "icbacak" to "İç bacak", "baldir" to "Baldır", "boyun" to "Boyun", "tum" to "Tüm vücut", "kardiyo" to "Kardiyo", "esneme" to "Esneme")
    val gear by lazy { all.groupingBy { it.q }.eachCount().entries.sortedByDescending { it.value }.map { it.key } }

    fun indexOf(name: String) = index[key(name)] ?: -1
    fun find(name: String) = all.getOrNull(indexOf(name))
    /** Kilosu yardım olan hareketler: ne kadar az, o kadar iyi. */
    fun assisted(name: String) = key(name).let { it == "destekli barfiks" || it == "destekli dips" }
    fun unit(name: String) = find(name)?.u ?: "tekrar"

    /** Dosyaları açılışta arka planda okur, liste ilk açıldığında beklemesin. */
    fun warm() { Thread { runCatching { all; searchable; Body.warm(); Stage.warm() } }.apply { isDaemon = true }.start() }

    fun fold(s: String) = key(s).map { when (it) { 'ı' -> 'i'; 'ç' -> 'c'; 'ğ' -> 'g'; 'ö' -> 'o'; 'ş' -> 's'; 'ü' -> 'u'; else -> it } }.joinToString("")

    /** Türkçe harf farkı gözetmeden, her kelimeyi ayrı arar. */
    fun search(q: String, muscle: String?, gear: String?): List<Int> {
        val words = fold(q).split(Regex("\\s+")).filter { it.isNotEmpty() }
        return all.indices.filter { i -> (muscle == null || all[i].k == muscle) && (gear == null || all[i].q == gear) && words.all { it in searchable[i] } }
    }

    /** Programa eklenecek ilk değerler: rekor varsa o, yoksa ekipmana göre hafif bir başlangıç. */
    fun starter(name: String, best: Best?): Exercise {
        val m = find(name); val u = m?.u
        val kg = if (m?.k == "kardiyo") 0.0 else when (m?.q) { null -> 20.0; "Halter", "Makine", "Smith" -> 20.0; "Dambıl", "Plaka" -> 10.0; "Kablo", "EZ bar" -> 15.0; "Kettlebell" -> 12.0; "Sağlık topu" -> 6.0; else -> 0.0 }
        return Exercise(m?.a ?: name, if (u == "dk") 1 else if (m?.k == "esneme") 2 else 3, best?.reps ?: when (u) { "sn" -> 30; "dk" -> 15; else -> 10 }, best?.kg ?: kg)
    }
}
