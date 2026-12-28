package com.rustproof.app

import kotlin.math.abs

/**
 * Yazılan hareket adını kütüphanedekine bağlar. İki dildeki yazılışlar Builder.data.soz ile ortak sözcüklere iner, sıra önemsizdir.
 * Builder.data.sinif ayırt edici sözcüklerdir (alet, açı, duruş, tutuş). web/kur.js aynı kuralları taşır: ikisi birlikte değişir.
 */
object Names {
    private class Name(val at: Int, val tok: List<String>, val ham: String) { val key = tok.sorted().joinToString(" ") }
    private val D get() = Builder.data
    private val TOOL = mapOf("Halter" to "halter", "Dambıl" to "dambil", "Kablo" to "kablo", "Makine" to "makine", "Smith" to "smith", "Kettlebell" to "kettlebell", "EZ bar" to "ez", "Direnç lastiği" to "lastik", "Plaka" to "plaka", "Vücut ağırlığı" to "vucut", "Sağlık topu" to "saglik")
    private val SPLIT = Regex("[^a-z0-9]+"); private val APOSTROPHE = Regex("['’`]")

    private fun root(w: String): String { D.yazim[w]?.let { return it }; val k = if (w.length > 3 && w.endsWith("s") && !w.endsWith("ss") && !w.endsWith("us") && !w.endsWith("is")) w.dropLast(1) else w; return D.yazim[k] ?: k }
    private fun parts(s: String) = Library.fold(s).replace(APOSTROPHE, "").split(SPLIT).filter { it.isNotEmpty() }.map(::root)
    private val dictionary by lazy { HashMap<String, List<String>>().apply { for ((k, v) in D.soz) putIfAbsent(parts(k).joinToString(" "), if (v.isEmpty()) emptyList() else v.split(' ')) } }
    private val known by lazy { dictionary.values.flatten().toHashSet() }
    private fun kind(t: String) = D.sinif[t]

    /** Sözlükte ve kütüphanede geçen bütün sözcükler. Bilinmeyen sözcük, tek bir en yakını varsa ona düzeltilir: pusdown = pushdown. */
    private val words by lazy { (dictionary.keys.flatMap { it.split(' ') } + known + Library.all.flatMap { parts(it.a) + parts(it.e) } + D.es.keys.flatMap(::parts)).filter { it.isNotEmpty() }.toSortedSet().toList() }
    private val fixed = java.util.concurrent.ConcurrentHashMap<String, String>()
    private fun spell(w: String): String = if (w.length < 4 || w.any { it.isDigit() }) w else fixed.getOrPut(w) {
        if (words.binarySearch(w) >= 0) return@getOrPut w
        var d = 3; var b = w; var n = 0
        for (v in words) { val x = maxOf(v.length, w.length); if (x < 5 || v.length < 4) continue; val g = gap(w, v); if (g > (if (x >= 8) 2 else 1)) continue; if (g < d) { d = g; b = v; n = 1 } else if (g == d) n++ }
        if (n == 1) b else w
    }
    /** Önce alet ve taraf sözcükleri çıkar, kalanlar öbek öbek çevrilir: "front cable raise" = "cable front raise". */
    private fun tokens(s: String): List<String> {
        val out = LinkedHashSet<String>()
        fun scan(w: List<String>, first: Boolean): List<String> {
            val left = ArrayList<String>(); var i = 0
            while (i < w.size) {
                var n = minOf(5, w.size - i); var v: List<String>? = null
                while (n > 0) { v = dictionary[w.subList(i, i + n).joinToString(" ")]; if (v != null && (!first || (v.isNotEmpty() || w[i] != "on") && v.all { kind(it) == "ekip" || kind(it) == "taraf" })) break; n-- }
                if (n > 0) out += v!! else if (first) left += w[i] else out += w[i]
                i += maxOf(n, 1)
            }
            return left
        }
        scan(scan(parts(s), true), false)
        return out.toList()
    }
    /** Elle eşlenen adın saklandığı anahtar: harf, ek ve noktalama farkı gözetmez. */
    fun key(s: String) = parts(s).joinToString(" ")
    /** Parantez içi "(Dumbbell)" gibi yalnız ayırt edici sözcüklerden mi oluşuyor. */
    fun telling(s: String) = tokens(s).let { t -> t.isNotEmpty() && t.all { kind(it) != null } }

    private val names: List<Name> by lazy {
        fun n(i: Int, s: String) = Name(i, tokens(s), parts(s).joinToString(""))
        Library.all.flatMapIndexed { i, m -> listOf(n(i, m.a), n(i, m.e)) } + D.es.mapNotNull { (k, v) -> Library.indexOf(v).takeIf { it >= 0 }?.let { n(it, k) } }
    }
    private val byText by lazy { HashMap<String, Int>().apply { for (n in names) if (n.ham.isNotEmpty()) putIfAbsent(n.ham, n.at) } }
    private val byKey by lazy { HashMap<String, Int>().apply { for (n in names) if (n.key.isNotEmpty()) putIfAbsent(n.key, n.at) } }
    fun warm() { names; byText; byKey }

    /** Harf farkı; yan yana iki harfin yer değiştirmesi tek fark sayılır. */
    private fun gap(a: String, b: String): Int {
        if (abs(a.length - b.length) > 2) return 9
        var p = IntArray(b.length + 1) { it }; var o = p
        for (i in 1..a.length) {
            val c = IntArray(b.length + 1); c[0] = i
            for (j in 1..b.length) {
                c[j] = minOf(p[j] + 1, c[j - 1] + 1, p[j - 1] + if (a[i - 1] == b[j - 1]) 0 else 1)
                if (i > 1 && j > 1 && a[i - 1] == b[j - 2] && a[i - 2] == b[j - 1]) c[j] = minOf(c[j], o[j - 2] + 1)
            }
            o = p; p = c
        }
        return p[b.length]
    }
    private fun near(a: String, b: String): Double {
        if (a == b) return 1.0
        val x = maxOf(a.length, b.length)
        return when {
            minOf(a.length, b.length) >= 4 && (a.startsWith(b) || b.startsWith(a)) && abs(a.length - b.length) <= 2 -> .95
            x >= 5 && gap(a, b) <= 1 -> .85
            x >= 8 && gap(a, b) <= 2 -> .8
            else -> 0.0
        }
    }
    private fun without(n: Name, k: String) = n.tok.none { kind(it) == k }

    /** Yazılan ayırt edici sözcük adda geçmiyor ama zaten öyle mi: aleti aynı, ayakta, düz sehpa, iki kol. */
    private fun implied(t: String, n: Name): Boolean {
        val m = Library.all[n.at]
        return t == TOOL[m.q] || t == "ayakta" && without(n, "poz") || t == "duzsehpa" && without(n, "aci") || t == "cift" && without(n, "taraf") || t == "donusumlu" || t == m.k ||
            t == "bentover" && "row" in n.tok || t == "halat" && m.q == "Kablo" || t == "oturarak" && m.q == "Makine" && without(n, "poz")
    }
    private fun score(q: List<String>, n: Name): Double {
        val m = Library.all[n.at]; var top = 0.0; var missing = 0; var fine = 0.0; var core = 0; val used = HashSet<Int>()
        for (t in q) {
            var e = 0.0; var j = -1
            n.tok.forEachIndexed { i, w ->
                if ((kind(t) != null) != (kind(w) != null) && t != w) return@forEachIndexed
                val v = if (t in known && w in known) (if (t == w) 1.0 else 0.0) else near(t, w)
                if (v > e) { e = v; j = i }
            }
            if (e > 0) { top += e; used += j; if (kind(t) == null) core++ } else if (implied(t, n)) { top++; fine += .02 } else missing++
        }
        var extra = 0
        n.tok.forEachIndexed { i, w ->
            if (i in used) return@forEachIndexed
            if (w == TOOL[m.q] || w == "ayakta" || w == "duzsehpa" || w == "cift" || w == "bentover" || w == m.k) fine += .03
            else { extra++; fine += if (kind(w) == "aci") .2 else if (kind(w) != null) .12 else .1 }
        }
        if (core == 0 && !(q.size == 1 && n.tok.size == 1)) missing++
        if (extra > 0 && q.size == 1) fine += .11
        return top / q.size * (if (missing > 0) .75 * (1 - missing.toDouble() / (q.size + 1)) else 1.0) - (if (missing > 0) fine / 2 else fine)
    }
    private fun ranked(name: String): List<Pair<Int, Double>> {
        val raw = parts(name); val right = raw.map(::spell); val q = tokens(right.joinToString(" ")); if (q.isEmpty() || q.size > 10) return emptyList()
        val ham = parts(name).joinToString(""); val same = byText[ham] ?: byKey[q.sorted().joinToString(" ")]
        val foreign = q.any { it !in known }; val best = HashMap<Int, Double>()
        for (n in names) {
            if (n.tok.isEmpty()) continue
            var v = score(q, n)
            if (v < .9 && foreign && ham.length >= 7 && abs(ham.length - n.ham.length) <= 1 && gap(ham, n.ham) <= 1) v = .9
            if (v > (best[n.at] ?: .2)) best[n.at] = minOf(v, .99)
        }
        val own = Store.state.settings.names[key(name)]?.let(Library::indexOf) ?: -1
        if (own >= 0) { for ((k, v) in best.toMap()) if (v == 1.0) best[k] = .99; best[own] = 1.0 } else if (same != null) { if (right != raw) { for ((k, v) in best.toMap()) best[k] = minOf(v, .98); best[same] = .99 } else best[same] = 1.0 }
        return best.toList().sortedWith(compareByDescending<Pair<Int, Double>> { it.second }.thenBy { it.first })
    }

    /** Kütüphanedeki en yakın hareket ve ne kadar emin olduğu. */
    fun match(name: String): Pair<Int, Double>? = ranked(name).firstOrNull()
    /** Bulunamayan ada en yakın hareketler. */
    fun close(name: String, n: Int = 6): List<Int> = ranked(name).take(n).map { it.first }
}
