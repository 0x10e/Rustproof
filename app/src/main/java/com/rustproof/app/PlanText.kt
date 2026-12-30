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
    private val GROUPS = ("gogus sirt bacak omuz kol ust alt vucut itis cekis push pull leg legs upper lower full body tum chest back shoulder shoulders arm arms biceps bicep triceps tricep karin abs core glutes quads hamstrings calves kalca kanat trapez on baldir " +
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
    private const val U = "sn|saniye|sec(?:onds?)?|dk|dakika|min(?:utes?)?"
    private const val KGU = "kg|kilo|lbs?(?![a-z])|pounds?"
    private const val NUM = "\\d{1,3}(?:[.,]\\d{1,2})?"
    /** Sayı burada bitiyor ve ardından kilo gelmiyor: "4x8, 60 kg" içinde 60 tekrar sanılmasın. */
    private const val END = "(?!\\d|[.,]\\d+\\s*(?:$KGU)|\\s*(?:$KGU))"
    private const val N = "(\\d{1,3})$END(?:\\s*(?:[-–/]\\s*\\d{1,3}|,\\s*[1-3]?\\d)$END(?!\\s*(?:x|set|seri)))*"
    private const val SET = "(?:set|seri)[a-z]*\\s*(?:x|\\*|,|of|-|:)?"
    /** 3x40 sn, 3 set 1,5 dk */
    private val TIMED = Regex("(?<![\\d.,])(\\d{1,2})\\s*(?:$SET|x|\\*)\\s*(\\d{1,3}(?:[.,]\\d)?)(?:\\s*[-–/]\\s*\\d{1,3})?\\s*($U)(?![a-z])")
    /** 3 set 10 tekrar */
    private val NAMED = Regex("(?<!\\d)(\\d{1,2})\\s*$SET\\s*$N(?:\\s*(?:tekrar|reps?)[a-z]*)?")
    /** 3x10, 3x10x60 */
    private val CROSS = Regex("(?<![\\d.,])(\\d{1,2})\\s*[x*]\\s*$N(\\s*(?:tekrar|reps?)(?![a-z]))?(?:\\s*[x@]\\s*($NUM)(?!\\d|\\s*%)\\s*($KGU)?)?")
    private val SETS = listOf(TIMED, NAMED, CROSS)
    private val BACK = Regex("(?<!\\d)(\\d{1,3})(?:\\s*[-–]\\s*\\d{1,3})?\\s*(?:tekrar|reps?)[a-z]*\\s*(?:x|\\*|,|-)?\\s*(\\d{1,2})\\s*(?:set|seri)[a-z]*")
    private val ONLYSET = Regex("(?<!\\d)(\\d{1,2})\\s*(?:(?:set|seri)[a-z]*|x(?=\\s|$))")
    private val ONLYREP = Regex("(?<!\\d)(\\d{1,3})(?:\\s*[-–]\\s*\\d{1,3})?\\s*(?:tekrar|reps?)(?![a-z])")
    private val TABLE = Regex("(?<=[a-z)])\\s+(\\d{1,2})\\s+(\\d{1,3})(?:\\s*[-–/]\\s*\\d{1,3})?(?:\\s+($NUM))?\\s*$")
    private val LAST = Regex("^[\\s,-]*($NUM)\\s*$")
    private val KG = Regex("(?:(?<!\\d)2\\s*x\\s*)?(?<![\\d.,])($NUM)\\s*($KGU)[a-z]*")
    private val AT = Regex("@\\s*($NUM)(?!\\d)()")
    private val TIME = Regex("(?<!\\d)(\\d{1,3}(?:[.,]\\d)?)\\s*($U)(?![a-z])")
    private const val REST_WORD = "(?:$NUM\\s*(?:$U|s)\\.?\\s*)?(?<![a-z])(?:dinlen[a-z]*|rest|ara|mola)(?![a-z])"
    private val PAUSE = Regex("$REST_WORD(?:(?!\\d{1,3}(?:[.,]\\d+)?\\s*(?:$KGU|tekrar|rep))[^)])*")
    private val PAREN = Regex("\\(([^)]*)\\)")
    private val NOISE = Regex("(?:@\\s*)?%\\s*\\d{1,3}|(?:@\\s*)?\\d{1,3}\\s*%(?!\\s*\\d)|(?:@\\s*)?(?:rpe|rir)\\s*@?\\s*\\d{1,2}(?:[.,]5)?(?:\\s*-\\s*\\d{1,2})?|@\\s*(?:10|\\d)(?:[.,]5)?(?!\\d|[.,]\\d|\\s*(?:$KGU))|(?:son\\s+set[a-z]*\\s+)?drop\\s?sets?(?![a-z])")
    private val MARK = Regex("^\\s*(?:\\d{1,2}\\s*[.):]\\s*(?=\\D)|[a-g]\\d{1,2}\\s*[.):-]?\\s+(?=[a-z])|[-•*·>–—✓☐□]+\\s*|(?:super|giant|bi)[ -]?set\\s*(?:\\d{1,2}\\s*)?(?:[:.-]+\\s*|(?=\\s|$)))+")

    class Line(val name: String, val sets: Int?, val reps: Int?, val kg: Double?, val seconds: Boolean, val minutes: Boolean, val time: Int = 0) { val counted get() = sets != null || reps != null }
    private fun dbl(s: String) = s.replace(',', '.').toDouble()
    private fun kilos(n: String, unit: String) = dbl(n).let { if (unit.startsWith("lb") || unit.startsWith("po")) kotlin.math.floor(it * .4536 * 2 + .5) / 2 else it }
    fun line(raw: String): Line {
        // Sırası korunan iki kopya: birinde aranır, aynı yerler ötekinden kesilir.
        var t = raw.replace('×', 'x').replace('✕', 'x').replace('\t', ' ')
        var sets: Int? = null; var reps: Int? = null; var kg: Double? = null; var time: Double? = null; var min = false; var at = -1
        fun cut(r: Regex): MatchResult? { val m = r.find(low(t).takeIf { it.length == t.length } ?: return null) ?: return null; t = t.take(m.range.first) + " " + t.drop(m.range.last + 1); return m }
        cut(MARK); cut(PAUSE); while (cut(NOISE) != null) Unit
        var swap = false
        fun set(): Int? = (cut(TIMED)?.also { if (sets == null) { time = dbl(it.groupValues[2]); min = it.groupValues[3][0] in "dm" } }
            ?: cut(NAMED)?.also { if (sets == null) reps = it.groupValues[2].toInt() }
            ?: cut(CROSS)?.also { m -> if (sets == null) { reps = m.groupValues[2].toInt(); swap = m.groupValues[3].isEmpty(); at = m.range.first; if (m.groupValues[4].isNotEmpty()) kg = kilos(m.groupValues[4], m.groupValues[5]) } })?.groupValues?.get(1)?.toInt()
        // "3x8 + 1x12": setler toplanır, tekrar ilkinden gelir.
        while (true) { val n = set() ?: break; sets = (sets ?: 0) + n }
        if (sets == null) cut(BACK)?.let { reps = it.groupValues[1].toInt(); sets = it.groupValues[2].toInt() }
        while (true) { val m = cut(KG) ?: (if (kg == null) cut(AT) else null) ?: break; if (kg == null) kg = kilos(m.groupValues[1], m.groupValues[2]) }
        if (sets == null) cut(ONLYSET)?.let { sets = it.groupValues[1].toInt() }
        if (reps == null && time == null) cut(ONLYREP)?.let { reps = it.groupValues[1].toInt() }
        if (sets == null && reps == null) cut(TABLE)?.let { sets = it.groupValues[1].toInt(); reps = it.groupValues[2].toInt(); it.groupValues[3].takeIf { k -> k.isNotEmpty() }?.let { k -> kg = dbl(k) } }
        // Tekrarı yazılmış harekette kalan süre dinlenmedir.
        cut(TIME)?.let { if (reps == null && time == null) { time = dbl(it.groupValues[1]); min = it.groupValues[2][0] in "dm" } }
        if (at >= 0 && kg == null) LAST.find(t.drop(at))?.let { kg = dbl(it.groupValues[1]); t = t.take(at) }
        // "10x3" çoğu zaman 10 tekrar 3 settir.
        val s = sets; val r = reps
        if (swap && s != null && r != null && s >= 8 && r <= 5) { sets = r; reps = s }
        val d = time; if (d != null) reps = kotlin.math.floor(d + .5).toInt()
        val name = t.replace(PAREN) { m -> if (Names.telling(m.groupValues[1])) " ${m.groupValues[1]} " else " " }.replace(Regex("(?i)\\b(?:tekrar|reps?|sn|sets?|kg)\\b"), " ").replace(Regex("[\\s:|=_~–—]+"), " ").replace(Regex("(?:\\s[-x,.+*/])+(?=\\s|$)"), " ").trim(' ', '-', ',', '.', '*', '/', '+', ';', '@', '(', ')')
        return Line(name, sets?.coerceIn(1, 12), reps?.coerceIn(1, 600), kg, d != null && !min, d != null && min, if (d == null) 0 else kotlin.math.floor(d * (if (min) 60 else 1) + .5).toInt())
    }

    /** Kütüphanedeki en yakın hareket ve ne kadar emin olduğu. */
    fun match(name: String) = Names.match(name)

    // ---- bütün metin ----
    private val TAIL = Regex("^(?:[\\sx@,-]*$NUM\\s*(?:$KGU)[a-z]*|\\s*(?:tekrar|reps?|$U)(?![a-z])|[\\s,-]*$REST_WORD)+")
    private fun hits(f: String): List<IntRange> { val out = ArrayList<IntRange>(); for (r in SETS.flatMap { it.findAll(f) }.map { it.range }.sortedWith(compareBy({ it.first }, { -it.last }))) if (out.isEmpty() || r.first > out.last().last) out += r; return out }
    private fun pieces(line: String): List<String> {
        val f = low(line); if (f.length != line.length) return listOf(line)
        val hits = hits(f)
        if (hits.size < 2) return listOf(line)
        // Bir satırda birkaç hareket: her set yazısından sonra, sıradaki ad başlarken böl.
        val out = ArrayList<String>(); var from = 0
        for ((i, h) in hits.withIndex()) {
            if (i == hits.lastIndex) break
            var cut = h.last + 1
            TAIL.find(f.drop(cut))?.let { cut += it.value.length }
            if (cut > hits[i + 1].first) continue
            if (f.substring(cut, hits[i + 1].first).any { it.isLetter() } && cut > from) { out += line.substring(from, cut); from = cut }
        }
        out += line.substring(from)
        return out.map { it.trim(' ', ',', ';', '+', '|') }.filter { it.isNotEmpty() }
    }
    private fun sure(name: String) = match(name)?.second ?: 0.0
    /** "A + B 3x12" ya da "A, B, C": her parça tek başına bir hareketse ayrılır, set yazısı sondaysa hepsine geçer. */
    private fun together(p: String): List<String> {
        for (r in listOf(Regex("\\s\\+\\s*(?=\\p{L})"), Regex(",(?=\\s*\\p{L})"))) {
            val c = p.split(r); if (c.size < 2 || !c.all { sure(line(it).name) >= .86 } || sure(line(p).name) == 1.0) continue
            val f = low(c.last()); val at = if (f.length == c.last().length) hits(f).firstOrNull()?.first else null
            return if (at == null) c else c.map { if (line(it).counted) it else it + " " + c.last().substring(at) }
        }
        return listOf(p)
    }
    private val tr = java.util.Locale.forLanguageTag("tr-TR")
    private fun big(s: String) = s.replaceFirstChar { it.titlecase(tr) }

    const val SURE = .8
    fun parse(text: String): Result {
        val days = ArrayList<Day>(); val notes = HashMap<String, String>(); val skipped = ArrayList<String>()
        val lines = text.split('\n', ';', '\r').map { it.replace('|', ' ').trim() }.filter { l -> low(l).let { f -> (MARK.find(f)?.let { f.drop(it.value.length) } ?: f).any { it.isLetter() } } }
        val strong = lines.any { l -> head(l)?.strong == true }
        var cur: Day? = null; var off = false
        fun add(p: String): Boolean {
            val x = line(p); val m = match(x.name); if (x.name.count { it.isLetter() } < 3 && (m == null || m.second < 1)) return false
            val sure = m != null && m.second >= if (x.counted) SURE else .86
            if (!sure && !x.counted) return false
            val lib = if (sure) Library.all[m!!.first] else null
            val base = Library.starter(lib?.a ?: big(x.name.take(40)), null)
            val unit = lib?.u ?: "tekrar"
            val reps = when { x.reps == null -> base.reps; x.time > 0 && unit == "sn" -> x.time; x.time > 0 && unit == "dk" -> ((x.time + 30) / 60).coerceAtLeast(1); else -> x.reps }
            val e = base.copy(sets = x.sets ?: if (x.minutes) 1 else base.sets, reps = reps.coerceIn(1, 600), kg = x.kg ?: if (lib == null) 0.0 else base.kg)
            if (m == null || !sure) notes[e.id] = "" else if (m.second < 1) notes[e.id] = x.name
            (cur ?: Day("", null).also { cur = it; days += it }).ex += e
            return true
        }
        fun piecesOf(l: String) = pieces(l).flatMap(::together)
        for (l in lines) {
            val h = head(l)
            val known = h != null && !h.strong && line(l).counted
            if (h != null && !known) {
                if (REST.matches(Library.fold(h.rest))) { off = true; cur = null; continue }
                if (!h.strong && strong && !off) { val c = cur; if (c != null && c.ex.isEmpty() && c.name.isEmpty()) { days[days.lastIndex] = Day(h.rest.take(24), c.weekday); cur = days.last() }; continue }
                off = false
                val inline = h.strong && h.rest.isNotEmpty() && !words(h.rest).all { it in GROUPS } && (line(h.rest).counted || (match(h.rest)?.second ?: 0.0) >= .95)
                cur = Day(if (inline) "" else big(h.rest).take(24), h.weekday).also { days += it }
                if (inline) piecesOf(h.rest).forEach { if (!add(it)) skipped += it }
                continue
            }
            if (off) { if (line(l).counted && sure(line(l).name) >= SURE) skipped += l; continue }
            if (REST.matches(Library.fold(l))) continue
            piecesOf(l).forEach { if (!add(it)) skipped += it }
        }
        val some = days.filter { it.ex.isNotEmpty() }; val full = some.take(7); if (some.size > 7) skipped += tx("{0} gün (haftada en çok 7)", some.size - 7)
        return Result(full.mapIndexed { i, d -> if (d.name.isEmpty()) Day(name(d.ex) ?: "Antrenman ${'A' + i}", d.weekday, d.ex) else d }, notes, skipped)
    }

    /** Başlığı olmayan güne, en çok çalışan iki kasın adını verir. */
    fun name(ex: List<Exercise>): String? {
        val c = LinkedHashMap<String, Int>(); for (e in ex) Library.find(e.name)?.let { c.merge(Library.names[it.k] ?: it.k, e.sets, Int::plus) }
        val top = c.entries.sortedByDescending { it.value }.take(2)
        return when { top.isEmpty() -> null; c.size >= 5 -> "Tüm vücut"; else -> top.joinToString(" + ") { it.key } }
    }

    fun draft(text: String): Draft? {
        val r = parse(text); if (r.days.isEmpty()) return null
        val free = (Builder.spread(r.days.size) + (1..7)).distinct().filter { w -> r.days.none { it.weekday == w } }.toMutableList()
        val taken = HashSet<Int>(); val moved = ArrayList<String>(); val program = LinkedHashMap<Int, Workout>()
        r.days.forEachIndexed { i, d ->
            val w = d.weekday?.takeIf { taken.add(it) } ?: free.firstOrNull { taken.add(it) } ?: return@forEachIndexed
            if (d.weekday != null && w != d.weekday) moved += tx("{0} iki kez yazılmış, ikincisi {1} gününe kondu.", dayName(d.weekday), dayName(w))
            program[w] = Workout(d.name, PlateColor.entries[i % PlateColor.entries.size], d.ex)
        }
        val n = r.days.sumOf { it.ex.size }
        val why = buildList {
            add(tx("{0} gün, {1} hareket okundu.", program.size, n))
            missing(r.notes)?.let { add(it) }
            addAll(moved)
            if (r.skipped.isNotEmpty()) add(tx("Okunamayan: ") + r.skipped.take(4).joinToString(", ") { it.take(30) } + if (r.skipped.size > 4) tx(" ve {0} satır daha.", r.skipped.size - 4) else ".")
        }
        return Draft(tx("Senin programın"), why, program.toSortedMap(), r.notes, written = true)
    }

    // ---- "4 gün üst alt, evde dambılım var" ----
    class Wish(val split: String?, val profile: Profile, val cm: Int?, val kg: Double?)
    fun wish(text: String, base: Profile): Wish? {
        val f = Library.fold(text).replace('\n', ' '); fun has(r: String) = Regex(r).containsMatchIn(f)
        var hit = false; fun <T> on(v: T): T { hit = true; return v }
        val split = when {
            has("arnold") -> on("arnold"); has("\\bust\\b.{0,20}\\balt\\b|upper.{0,12}lower") -> on("ustalt")
            has("itis|cekis|\\bppl\\b|push.{0,8}pull") -> on("icb"); has("tum vucut|full[ -]?body|butun vucut") -> on("tum"); has("bolgesel|bro ?split|body ?part|her gun (?:bir|tek|ayri) kas") -> on("bolge"); else -> null
        }
        var p = base
        val named = WEEK.filter { it.second in 1..7 }.filter { (r, _) -> Regex("(?<![a-z])" + r.pattern.drop(1)).containsMatchIn(f) }.map { it.second }.toSet()
        val count = Regex("([1-7]|bir|iki|uc|dort|bes|alti|one|two|three|four|five|six)[\\s-]*(?:gun|day)").find(f)?.groupValues?.get(1)?.let { it.toIntOrNull() ?: (listOf("bir", "iki", "uc", "dort", "bes", "alti", "one", "two", "three", "four", "five", "six").indexOf(it) % 6 + 1) }
        if (named.isNotEmpty()) p = on(p.copy(days = named.take(6).toSet())) else if (count != null) p = on(p.copy(days = Builder.spread(count.coerceAtMost(6)).toSet()))
        else if (split != null) Builder.split(split).counts.let { c -> if (p.days.size !in c) p = p.copy(days = Builder.spread(c.last { it <= 5 }).toSet()) }
        when { has("yag yak|zayifla|kilo ver|\\bform|definasyon|yag oran|fat loss|(?:lose|burn).{0,8}(?:fat|weight)|\\blean|cutting") -> p = on(p.copy(goal = Goal.FIT)); has("\\bguc|kuvvet|strength|powerlift") -> p = on(p.copy(goal = Goal.STRENGTH)); has("\\bkas\\b|\\bkasl|hacim|buyu|kilo al|hipertrofi|muscle|hypertrophy|bulk") -> p = on(p.copy(goal = Goal.MUSCLE)) }
        when { has("aletsiz|ekipmansiz|vucut agirligi|alet yok|kalistenik|calisthenics|body ?weight|no equipment|without equipment|no gym") -> p = on(p.copy(gear = Gear.BODY)); has("dambil|dumbbell|dumbell") -> p = on(p.copy(gear = Gear.DUMBBELL)); has("salon|gym") -> p = on(p.copy(gear = Gear.GYM)); has("\\bevde\\b|at home") -> p = on(p.copy(gear = Gear.BODY)) }
        when { has("yeni basl|baslangic|ilk kez|hic yapmad|beginner|acemi|new to|just start") -> p = on(p.copy(level = Level.NEW)); has("ileri seviye|ileri duzey|advanced|yillardir") -> p = on(p.copy(level = Level.PRO)); has("orta seviye|orta duzey|intermediate|1 yil|bir yil") -> p = on(p.copy(level = Level.MID)) }
        val cm = (Regex("(?<!\\d)(1[4-9]\\d|2[01]\\d)\\s*(?:cm|boy|santim)").find(f) ?: Regex("(?<!\\d)([12])[.,](\\d\\d)(?!\\d)").find(f))?.let { on(if (it.groupValues.size > 2) it.groupValues[1].toInt() * 100 + it.groupValues[2].toInt() else it.groupValues[1].toInt()) }
        // Kilo ancak kişinin kendisini anlatıyorsa alınır: "2x10 kg dambıl" ya da "60 kg bench" vücut ağırlığı değildir.
        val kg = Regex("(?<![\\d.,x])(?<!x )(\\d{2,3})\\s*(?:kg|kilo(?!metre))([a-z']*)(?!\\s*(?:dambil|dumb|plaka|halter|bar|kettle))").find(f)?.takeIf { it.groupValues[2].contains('y') || cm != null || has("kilom |agirligim|\\bboy|i weigh|my weight") || hit && !has("press|bench|squat|deadlift|curl|\\brow\\b|\\bset|tekrar|kaldir|\\d\\s*x\\s*\\d") }?.groupValues?.get(1)?.toDouble()?.takeIf { it in 35.0..250.0 }?.let { on(it) }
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
