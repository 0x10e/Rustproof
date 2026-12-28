package com.rustproof.app

/**
 * Elle yazılmış, yapıştırılmış ya da fotoğraftan okunmuş programı anlar.
 * "Pazartesi: Göğüs" ya da "2. gün" başlık, "Bench press 4x8 60 kg" harekettir. Harf ve yazım hatalarına dayanıklıdır.
 */
object PlanText {
    class Day(val name: String, val weekday: Int?, val ex: MutableList<Exercise> = mutableListOf())
    class Result(val days: List<Day>, val notes: Map<String, String>, val skipped: List<String>)

    // ---- başlıklar ----
    private val WEEK = listOf("pazartesi|pzt|pts|monday|mon" to 1, "sali|tuesday|tue" to 2, "carsamba|wednesday|wed" to 3, "persembe|thursday|thu" to 4, "cumartesi|cmt|cts|saturday|sat" to 6, "cuma|friday|fri" to 5, "pazar|sunday|sun" to 7, "sal|cars?|pers?|cum|paz" to 0)
        .map { (p, d) -> Regex("^(?:$p)(?![a-z0-9])(?:\\s+gunu\\b)?") to d }
    private val SHORT = mapOf("sal" to 2, "car" to 3, "cars" to 3, "per" to 4, "pers" to 4, "cum" to 5, "paz" to 7)
    private val COUNT = Regex("^(?:(\\d{1,2})\\s*[.)]?\\s*(?:gun|day|antrenman)(?![a-z])|(?:gun|day|antrenman|workout)\\s*(?:\\d{1,2}|[a-f])(?![a-z0-9]))")
    private val GROUPS = ("gogus sirt bacak omuz kol ust alt vucut itis cekis push pull leg legs upper lower full body tum chest back shoulder shoulders arm arms biceps bicep triceps tricep karin abs core kalca kanat trapez on baldir " +
        "ve and gun gunu day antrenmani antrenman workout a b c d guc hipertrofi hacim").split(' ').toSet()
    private val REST = Regex("^(?:dinlen\\w*|off|rest|tatil|bos|mola)(?![a-z]).*")

    private class Head(val weekday: Int?, val rest: String, val strong: Boolean)
    /** Uzunluğu değiştirmeden sadeleştirir; bulunan yer asıl metinden kesilebilsin. */
    private fun low(s: String) = Library.fold(".$s.").drop(1).dropLast(1)
    private fun words(s: String) = Library.fold(s).split(Regex("[^a-z0-9']+")).filter { it.isNotEmpty() }
    private fun head(line: String): Head? {
        val t = line.trim().trimStart('*', '#', '-', '•', '·', '>', '[', ' '); val f = Library.fold(t)
        fun rest(n: Int) = t.drop(n).trim().trimStart(':', '-', '–', '—', '.', ')', '=', '/', '*', ']', ' ').trimEnd(':', '*', ' ')
        for ((r, d) in WEEK) r.find(f)?.let { m ->
            if (d != 0) return Head(d, rest(m.value.length), true)
            val after = f.drop(m.value.length)
            if (after.isBlank() || after.trimStart().first() in ":-–.") return Head(SHORT[m.value.trim()], rest(m.value.length), true)
        }
        COUNT.find(f)?.let { return Head(null, rest(it.value.length), true) }
        val w = words(t)
        if (w.isNotEmpty() && w.size <= 7 && w.all { it in GROUPS } && w.any { it.length > 2 && it != "gun" }) return Head(null, t.trimEnd(':', '*', ' '), false)
        return null
    }

    fun isDay(s: String) = head(s)?.let { h -> h.strong || words(s).size <= 3 } == true && !line(s).counted

    // ---- set, tekrar, kilo ----
    private const val N = "(\\d{1,3})(?:\\s*[-–/,]\\s*\\d{1,3}(?!\\s*(?:x|set|kg)))*"
    private val SETS = listOf(
        Regex("(?<![\\d.,])(\\d{1,2})\\s*[x*]\\s*$N(?:\\s*x\\s*(\\d{1,3}(?:[.,]\\d{1,2})?))?"),
        Regex("(?<!\\d)(\\d{1,2})\\s*(?:set|seri)[a-z]*\\s*(?:x|\\*|,|of|-|:)?\\s*$N(?!\\s*kg)"),
    )
    private val BACK = Regex("(?<!\\d)(\\d{1,3})(?:\\s*[-–]\\s*\\d{1,3})?\\s*(?:tekrar|reps?)[a-z]*\\s*(?:x|\\*|,|-)?\\s*(\\d{1,2})\\s*(?:set|seri)[a-z]*")
    private val ONLYSET = Regex("(?<!\\d)(\\d{1,2})\\s*(?:set|seri)[a-z]*")
    private val TABLE = Regex("(?<=[a-z)])\\s+(\\d{1,2})\\s+(\\d{1,3})(?:\\s*[-–/]\\s*\\d{1,3})?(?:\\s+(\\d{1,3}(?:[.,]\\d{1,2})?))?\\s*$")
    private val LAST = Regex("(?<=[a-z ]) (\\d{1,3}(?:[.,]\\d{1,2})?)\\s*$")
    private val KG = Regex("(?<![\\d.,])(\\d{1,3}(?:[.,]\\d{1,2})?)\\s*(?:kg|kilo)[a-z]*")
    private val TIME = Regex("(?<!\\d)(\\d{1,3})\\s*(sn|saniye|sec|seconds?|dk|dakika|min|minutes?)(?![a-z])")
    private val PAUSE = Regex("(?:\\d{1,3}\\s*(?:sn|dk|saniye|dakika|sec|min)\\.?\\s*)?(?:dinlen[a-z]*|rest|ara)(?![a-z]).*$")
    private val PAREN = Regex("\\(([^)]*)\\)")
    private val NOISE = Regex("(?:@|rpe|rir)\\s*\\d{1,2}(?:[.,]5)?(?:\\s*-\\s*\\d{1,2})?")

    class Line(val name: String, val sets: Int?, val reps: Int?, val kg: Double?, val seconds: Boolean, val minutes: Boolean) { val counted get() = sets != null || reps != null }
    fun line(raw: String): Line {
        // Sırası korunan iki kopya: birinde aranır, aynı yerler ötekinden kesilir.
        var t = raw.replace('×', 'x').replace('✕', 'x').replace('\t', ' ').replace(Regex("^\\s*(?:\\d{1,2}\\s*[.):]\\s*(?=\\D)|[-•*·>–—✓☐□]+\\s*)+"), "")
        var sets: Int? = null; var reps: Int? = null; var kg: Double? = null; var sec = false; var min = false
        fun cut(r: Regex): MatchResult? { val m = r.find(low(t).takeIf { it.length == t.length } ?: return null) ?: return null; t = t.removeRange(m.range).let { it.take(m.range.first) + " " + it.drop(m.range.first) }; return m }
        cut(PAUSE); cut(NOISE)
        val a = SETS.firstNotNullOfOrNull { cut(it) }
        if (a != null) { sets = a.groupValues[1].toInt(); reps = a.groupValues[2].toInt(); a.groupValues.getOrNull(3)?.takeIf { it.isNotEmpty() }?.let { kg = it.replace(',', '.').toDouble() } }
        else cut(BACK)?.let { reps = it.groupValues[1].toInt(); sets = it.groupValues[2].toInt() }
        cut(KG)?.let { kg = it.groupValues[1].replace(',', '.').toDouble() }
        if (sets == null) cut(ONLYSET)?.let { sets = it.groupValues[1].toInt() }
        if (sets == null) cut(TABLE)?.let { sets = it.groupValues[1].toInt(); reps = it.groupValues[2].toInt(); it.groupValues[3].takeIf { k -> k.isNotEmpty() }?.let { k -> kg = k.replace(',', '.').toDouble() } }
        cut(TIME)?.let { val n = it.groupValues[1].toInt(); if (it.groupValues[2][0] in "dm") { min = true; reps = n } else { sec = true; reps = n } }
        if (reps != null && Regex("^\\s*(?:sn|saniye|sec)(?![a-z])").containsMatchIn(low(t))) sec = true
        // "10x3" çoğu zaman 10 tekrar 3 settir.
        if (a != null && kg == null && !sec && !min) cut(LAST)?.let { kg = it.groupValues[1].replace(',', '.').toDouble() }
        val s = sets; val r = reps
        if (s != null && r != null && s >= 8 && r <= 5 && !sec && !min) { sets = r; reps = s }
        val name = t.replace(PAREN) { m -> if (Names.telling(m.groupValues[1])) " ${m.groupValues[1]} " else " " }.replace(Regex("(?i)\\b(?:tekrar|reps?|sn|sets?|kg)\\b"), " ").replace(Regex("[\\s:|=_~–—]+"), " ").replace(Regex("(?:\\s[-x,.+*/])+(?=\\s|$)"), " ").trim(' ', '-', ',', '.', '*', '/', '+', ';')
        return Line(name, sets?.coerceIn(1, 12), reps?.coerceIn(1, 600), kg, sec, min)
    }

    /** Kütüphanedeki en yakın hareket ve ne kadar emin olduğu. */
    fun match(name: String) = Names.match(name)

    // ---- bütün metin ----
    private fun pieces(line: String): List<String> {
        val f = low(line); if (f.length != line.length) return listOf(line)
        val hits = SETS.flatMap { it.findAll(f) }.map { it.range }.sortedBy { it.first }
        if (hits.size < 2) return listOf(line)
        // Bir satırda birkaç hareket: her set yazısından sonra, sıradaki ad başlarken böl.
        val out = ArrayList<String>(); var from = 0
        for ((i, h) in hits.withIndex()) {
            if (i == hits.lastIndex) break
            var cut = h.last + 1
            Regex("^\\s*(?:\\d{1,3}(?:[.,]\\d+)?\\s*)?(?:kg|kilo|tekrar|reps?|sn|saniye)[a-z]*").find(f.drop(cut))?.let { cut += it.value.length }
            if (f.substring(cut, hits[i + 1].first).any { it.isLetter() } && cut > from) { out += line.substring(from, cut); from = cut }
        }
        out += line.substring(from)
        return out.map { it.trim(' ', ',', ';', '+', '|') }.filter { it.isNotEmpty() }
    }

    const val SURE = .8
    fun parse(text: String): Result {
        val days = ArrayList<Day>(); val notes = HashMap<String, String>(); val skipped = ArrayList<String>()
        val lines = text.split('\n', ';', '\r').map { it.replace('|', ' ').trim() }.filter { l -> l.any { it.isLetter() } }
        val strong = lines.any { l -> head(l)?.strong == true }
        var cur: Day? = null; var off = false
        fun add(p: String): Boolean {
            val x = line(p); if (x.name.count { it.isLetter() } < 3) return false
            val m = match(x.name); val sure = m != null && m.second >= if (x.counted) SURE else .86
            if (!sure && !x.counted) return false
            val lib = if (sure) Library.all[m!!.first] else null
            val base = Library.starter(lib?.a ?: x.name.take(40).replaceFirstChar { it.uppercaseChar() }, null)
            val unit = lib?.u ?: "tekrar"
            val reps = when { x.reps == null -> base.reps; x.minutes && unit == "sn" -> x.reps * 60; x.seconds && unit == "dk" -> (x.reps / 60).coerceAtLeast(1); else -> x.reps }
            val e = base.copy(sets = x.sets ?: if (x.minutes) 1 else base.sets, reps = reps.coerceIn(1, 600), kg = x.kg ?: if (lib == null) 0.0 else base.kg)
            if (m == null || !sure) notes[e.id] = "" else if (m.second < 1) notes[e.id] = x.name
            (cur ?: Day("", null).also { cur = it; days += it }).ex += e
            return true
        }
        fun piecesOf(l: String) = pieces(l).flatMap { p -> val c = p.split(Regex(",(?=\\s*\\p{L})")); if (c.size > 1 && c.count { q -> val x = line(q); (match(x.name)?.second ?: 0.0) >= .86 } == c.size) c else listOf(p) }
        for (l in lines) {
            val h = head(l)
            val known = h != null && !h.strong && line(l).counted
            if (h != null && !known) {
                if (REST.matches(Library.fold(h.rest))) { off = true; cur = null; continue }
                if (!h.strong && strong) { val c = cur; if (c != null && c.ex.isEmpty() && c.name.isEmpty()) { days[days.lastIndex] = Day(h.rest.take(24), c.weekday); cur = days.last() }; continue }
                off = false
                val inline = h.strong && h.rest.isNotEmpty() && !words(h.rest).all { it in GROUPS } && (line(h.rest).counted || (match(h.rest)?.second ?: 0.0) >= .95)
                cur = Day(if (inline) "" else h.rest.replaceFirstChar { it.uppercaseChar() }.take(24), h.weekday).also { days += it }
                if (inline) piecesOf(h.rest).forEach { if (!add(it)) skipped += it }
                continue
            }
            if (off) continue
            if (REST.matches(Library.fold(l))) continue
            piecesOf(l).forEach { if (!add(it)) skipped += it }
        }
        val full = days.filter { it.ex.isNotEmpty() }.take(7)
        return Result(full.mapIndexed { i, d -> if (d.name.isEmpty()) Day(name(d.ex) ?: "Antrenman ${'A' + i}", d.weekday, d.ex) else d }, notes, skipped)
    }

    /** Başlığı olmayan güne, en çok çalışan iki kasın adını verir. */
    fun name(ex: List<Exercise>): String? {
        val c = LinkedHashMap<String, Int>(); for (e in ex) Library.find(e.name)?.let { c.merge(Library.muscles[it.k] ?: it.k, e.sets, Int::plus) }
        val top = c.entries.sortedByDescending { it.value }.take(2)
        return when { top.isEmpty() -> null; c.size >= 5 -> "Tüm vücut"; else -> top.joinToString(" + ") { it.key } }
    }

    fun draft(text: String): Draft? {
        val r = parse(text); if (r.days.isEmpty()) return null
        val free = (Builder.spread(r.days.size) + (1..7)).distinct().filter { w -> r.days.none { it.weekday == w } }.toMutableList()
        val taken = HashSet<Int>(); val program = LinkedHashMap<Int, Workout>()
        r.days.forEachIndexed { i, d ->
            val w = d.weekday?.takeIf { taken.add(it) } ?: free.firstOrNull { taken.add(it) } ?: return@forEachIndexed
            program[w] = Workout(d.name, PlateColor.entries[i % PlateColor.entries.size], d.ex)
        }
        val n = r.days.sumOf { it.ex.size }
        val why = buildList {
            add("${program.size} gün, $n hareket okundu.")
            val odd = r.notes.values.count { it.isEmpty() }; if (odd > 0) add("$odd hareket kütüphanede yok, yazdığın adla eklendi.")
            if (r.skipped.isNotEmpty()) add("Okunamayan: " + r.skipped.take(4).joinToString(", ") { it.take(30) } + if (r.skipped.size > 4) " ve ${r.skipped.size - 4} satır daha." else ".")
        }
        return Draft("Senin programın", why, program.toSortedMap(), r.notes, written = true)
    }

    // ---- "4 gün üst alt, evde dambılım var" ----
    class Wish(val split: String?, val profile: Profile, val cm: Int?, val kg: Double?)
    fun wish(text: String, base: Profile): Wish? {
        val f = Library.fold(text).replace('\n', ' '); fun has(r: String) = Regex(r).containsMatchIn(f)
        var hit = false; fun <T> on(v: T): T { hit = true; return v }
        val split = when {
            has("arnold") -> on("arnold"); has("\\bust\\b.{0,20}\\balt\\b|upper.{0,12}lower") -> on("ustalt")
            has("itis|cekis|\\bppl\\b|push.{0,8}pull") -> on("icb"); has("tum vucut|full ?body|butun vucut") -> on("tum"); has("bolgesel|bro ?split|her gun (?:bir|tek|ayri) kas") -> on("bolge"); else -> null
        }
        var p = base
        val named = WEEK.filter { it.second in 1..7 }.filter { (r, _) -> Regex("(?<![a-z])" + r.pattern.drop(1)).containsMatchIn(f) }.map { it.second }.toSet()
        val count = Regex("([1-7]|bir|iki|uc|dort|bes|alti)\\s*(?:gun|day)").find(f)?.groupValues?.get(1)?.let { it.toIntOrNull() ?: (listOf("bir", "iki", "uc", "dort", "bes", "alti").indexOf(it) + 1) }
        if (named.isNotEmpty()) p = on(p.copy(days = named.take(6).toSet())) else if (count != null) p = on(p.copy(days = Builder.spread(count.coerceAtMost(6)).toSet()))
        else if (split != null) Builder.split(split).counts.let { c -> if (p.days.size !in c) p = p.copy(days = Builder.spread(c.last { it <= 5 }).toSet()) }
        when { has("yag yak|zayifla|kilo ver|form|definasyon|yag oran") -> p = on(p.copy(goal = Goal.FIT)); has("\\bguc|kuvvet|strength|powerlift") -> p = on(p.copy(goal = Goal.STRENGTH)); has("\\bkas\\b|\\bkasl|hacim|buyu|kilo al|hipertrofi") -> p = on(p.copy(goal = Goal.MUSCLE)) }
        when { has("aletsiz|ekipmansiz|vucut agirligi|alet yok|kalistenik|calisthenics") -> p = on(p.copy(gear = Gear.BODY)); has("dambil|dumbbell|dumbell") -> p = on(p.copy(gear = Gear.DUMBBELL)); has("salon|gym") -> p = on(p.copy(gear = Gear.GYM)); has("\\bevde\\b") -> p = on(p.copy(gear = Gear.BODY)) }
        when { has("yeni basl|baslangic|ilk kez|hic yapmad|beginner|acemi") -> p = on(p.copy(level = Level.NEW)); has("ileri seviye|ileri duzey|advanced|yillardir") -> p = on(p.copy(level = Level.PRO)); has("orta seviye|orta duzey|intermediate|1 yil|bir yil") -> p = on(p.copy(level = Level.MID)) }
        val cm = (Regex("(?<!\\d)(1[4-9]\\d|2[01]\\d)\\s*(?:cm|boy|santim)").find(f) ?: Regex("(?<!\\d)([12])[.,](\\d\\d)(?!\\d)").find(f))?.let { on(if (it.groupValues.size > 2) it.groupValues[1].toInt() * 100 + it.groupValues[2].toInt() else it.groupValues[1].toInt()) }
        val kg = Regex("(?<![\\d.,])(\\d{2,3})\\s*(?:kg|kilo(?!metre))").find(f)?.groupValues?.get(1)?.toDouble()?.takeIf { it in 35.0..250.0 }?.let { on(it) }
        return if (hit) Wish(split, p, cm, kg) else null
    }
}

/** Fotoğraftaki yazı parçaları ve yerleri. */
class Piece(val text: String, val l: Int, val t: Int, val r: Int, val b: Int) { val x get() = (l + r) / 2; val y get() = (t + b) / 2; val h get() = b - t }
object Layout {
    /** Parçaları okunma sırasına dizer: tablo satırlarını birleştirir, günler yan yana sütunsa sütun sütun okur. */
    fun text(all: List<Piece>): String {
        val rows = rows(all)
        val heads = rows.firstOrNull { r -> r.count { PlanText.isDay(it.text) } >= 2 } ?: return rows.joinToString("\n") { r -> r.joinToString("  ") { it.text } }
        val cols = heads.filter { PlanText.isDay(it.text) }; val top = cols.minOf { it.t }
        val body = all.filter { it !in cols && it.y > top }
        val by = body.groupBy { p -> cols.minBy { c -> if (p.l <= c.r && p.r >= c.l) 0 else minOf(kotlin.math.abs(p.l - c.l), kotlin.math.abs(p.x - c.x)) } }
        return cols.joinToString("\n") { c -> c.text + "\n" + rows(by[c].orEmpty()).joinToString("\n") { r -> r.joinToString("  ") { it.text } } }
    }
    private fun rows(all: List<Piece>): List<List<Piece>> {
        val out = ArrayList<MutableList<Piece>>()
        for (p in all.sortedBy { it.y }) {
            val r = out.lastOrNull()?.takeIf { g -> kotlin.math.abs(g.map { it.y }.average() - p.y) < .5 * minOf(p.h, g.minOf { it.h }).coerceAtLeast(1) }
            if (r != null) r += p else out += mutableListOf(p)
        }
        return out.map { r -> r.sortedBy { it.l } }
    }
}
