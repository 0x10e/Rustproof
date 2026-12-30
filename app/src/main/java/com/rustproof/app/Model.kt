package com.rustproof.app

import kotlinx.serialization.Serializable
import java.time.LocalDate
import java.time.temporal.ChronoUnit
import java.util.UUID
import kotlin.math.floor
import kotlin.math.roundToInt
import kotlin.math.sin

enum class PlateColor { RED, BLUE, YELLOW, GREEN, BLACK }
enum class Status { DONE, SHORT, MISSED, PAUSED }
enum class ThemeMode { LIGHT, DARK, SYSTEM }
/** Hareketlerin nasıl gösterildiği. */
enum class SoundPack(private val tr: String) { GYM("Salon"), SOFT("Yumuşak"), CLICK("Sade"); val label get() = tx(tr) }

fun newId(): String = UUID.randomUUID().toString().take(8)

@Serializable data class Exercise(val name: String, val sets: Int, val reps: Int, val kg: Double, val id: String = newId())
@Serializable data class Workout(val name: String, val color: PlateColor, val exercises: List<Exercise>) {
    val setCount get() = exercises.sumOf { it.sets }
}
@Serializable data class SetLog(val kg: Double, val reps: Int, val done: Boolean = false, val pr: Boolean = false)
@Serializable data class Session(val log: Map<String, Map<Int, SetLog>> = emptyMap(), val short: Boolean = false, val startedAt: Long = 0)
@Serializable data class Record(val name: String, val color: PlateColor, val status: Status, val sets: Int, val total: Int, val volume: Double, val prs: Int = 0, val minutes: Int = 0)
@Serializable data class Best(val kg: Double, val reps: Int, val first: Double, val at: String)
/** sets: o gün hareketin kaç seti yapıldı. Eski kayıtlarda 0, yani bilinmiyor. */
@Serializable data class Lift(val kg: Double, val reps: Int, val sets: Int = 0)
@Serializable data class Supplements(val creatine: Boolean = false, val protein: Boolean = false)
@Serializable data class Pause(val from: String, val to: String)
@Serializable data class Rest(val end: Long, val length: Long)

/** Kullanıcının kendi eklediği hatırlatma. sent: en son hangi gün gösterildi. */
@Serializable data class Reminder(val title: String, val time: String, val days: Set<Int>, val on: Boolean = true, val sent: String = "", val id: String = newId())

@Serializable data class Settings(
    val lang: Language = Language.SYSTEM,
    val theme: ThemeMode = ThemeMode.SYSTEM,
    val sound: Boolean = true,
    val soundPack: SoundPack = SoundPack.GYM,
    val haptics: Boolean = true,
    val restSeconds: Int = 90,
    val trainOn: Boolean = true, val trainAt: String = "18:30",
    val creatineOn: Boolean = true, val creatineAt: String = "09:00", val creatineDose: String = "5 g",
    val proteinOn: Boolean = true, val proteinAfter: Int = 30, val proteinDose: String = "1 ölçek",
    val weighOn: Boolean = true, val weighAt: String = "08:00", val weighDay: Int = 1,
    val goalKg: Double? = null,
    val heightCm: Int? = null,
    val profile: Profile = Profile(),
    /** Günde bir kez yeni sürüm var mı diye GitHub'a bakılsın mı. */
    val updates: Boolean = true,
    /** Elle eşlenen hareket adları: Names.key(yazılan) -> kütüphanedeki ad. */
    val names: Map<String, String> = emptyMap(),
)

/** Tek bir set: antrenmandaki yeri, hedefi ve kaydı. */
data class SetItem(val ex: Exercise, val index: Int, val kg: Double, val reps: Int, val done: Boolean, val pr: Boolean) {
    val key get() = ex.id + ":" + index
}
/** Vücut kitle indeksi: kilo / boy². Sınırlar Dünya Sağlık Örgütü'nün yetişkin sınıfları. */
class Bmi(kg: Double, val cm: Int) {
    private val m2 = cm / 100.0 * cm / 100.0
    val value = Math.round(kg / m2 * 10) / 10.0
    val label = when { value < 18.5 -> tx("Zayıf"); value < 25 -> tx("Normal"); value < 30 -> tx("Fazla kilolu"); else -> tx("Obez") }
    val low = kotlin.math.ceil(18.5 * m2 * 10) / 10; val high = floor(24.9 * m2 * 10) / 10
}
data class Stats(val done: Int, val planned: Int, val perfectWeeks: Int) {
    val percent get() = if (planned == 0) 0 else (done * 100.0 / planned).roundToInt()
}

/** Bir hareketin önceki ve bu dönemdeki en iyi seti. Farklar güçlenme yönünde artıdır: destekli harekette yardımın azalması kazançtır. */
class Gain(val name: String, val from: Lift, val to: Lift, val percent: Double?) {
    val kg get() = if (Library.assisted(name)) from.kg - to.kg else to.kg - from.kg
    val reps get() = to.reps - from.reps
    val up get() = better(name, to.kg, to.reps, from.kg, from.reps)
    val down get() = better(name, from.kg, from.reps, to.kg, to.reps)
}
/** Bir kasın bu ve önceki dönemdeki setleri, bilinmiyorsa boş. percent: o kasın hareketlerindeki ortalama güç farkı. */
class MuscleGain(val muscle: String, val sets: Int?, val before: Int?, val percent: Double?)
/** body: vücut kilosundaki fark. */
class Gains(val moves: List<Gain>, val muscles: List<MuscleGain>, val body: Double?) {
    val kg = moves.sumOf { it.kg }
    val percent = moves.mapNotNull { it.percent }.mean()
}
private fun List<Double>.mean() = if (isEmpty()) null else average()

/**
 * Uygulamanın bütün verisi. Değişmez: her işlem yeni bir kopya döndürür, geri alma da bu yüzden bedava.
 * Tarihler "2026-12-26" biçiminde metin, hafta günleri 1 (pazartesi) ile 7 (pazar) arası.
 */
@Serializable
data class AppState(
    val last: String = "",
    /** Saat geri alındıysa görülmüş en ileri gün ve oradan silinen, yeniden kapanacak günler. */
    val high: String = "",
    val reopen: Set<String> = emptySet(),
    val onboarded: Boolean = false,
    val sample: Boolean = false,
    val program: Map<Int, Workout> = emptyMap(),
    /** Taşınan günler. Değer programdaki hafta günü, 0 ise o gün boşaltılmış. */
    val moved: Map<String, Int> = emptyMap(),
    val history: Map<String, Record> = emptyMap(),
    val sessions: Map<String, Session> = emptyMap(),
    val lastSets: Map<String, Map<Int, Lift>> = emptyMap(),
    val best: Map<String, Best> = emptyMap(),
    val lifts: Map<String, Map<String, Lift>> = emptyMap(),
    val supplements: Map<String, Supplements> = emptyMap(),
    val weights: Map<String, Double> = emptyMap(),
    val closed: Set<String> = emptySet(),
    val pause: Pause? = null,
    /** Telafi edilen gün. Boşsa bugünün antrenmanı açık. */
    val active: String? = null,
    val rest: Rest? = null,
    val snooze: Map<String, Long> = emptyMap(),
    val custom: List<Reminder> = emptyList(),
    /** Kendi kurduğu, henüz kullanmadığı program. Yarıda bırakılırsa kaldığı yerden sürer. */
    val own: Map<Int, Workout> = emptyMap(),
    val settings: Settings = Settings(),
) {
    fun plan(draft: Boolean) = if (draft) own else program
    fun withPlan(draft: Boolean, p: Map<Int, Workout>) = if (draft) copy(own = p) else copy(program = p)
    fun planOn(day: String): Workout? = when (val m = moved[day]) {
        null -> program[weekday(day)]
        0 -> null
        else -> program[m]
    }

    fun pausedOn(day: String) = pause != null && day >= pause.from && day < pause.to
    fun nextPlanned(after: String) = (1..14).map { plus(after, it) }.firstOrNull { planOn(it) != null && !pausedOn(it) }

    /** Bugün hâlâ yapılmayı bekleyen bir antrenman var mı? */
    fun openOn(day: String) = planOn(day) != null && history[day] == null && !pausedOn(day)

    fun sets(day: String): List<SetItem> {
        val plan = planOn(day) ?: return emptyList()
        val s = sessions[day] ?: Session()
        val list = if (s.short) plan.exercises.take(3).map { it.copy(sets = minOf(2, it.sets)) } else plan.exercises
        return list.flatMap { e ->
            val known = lastSets[e.id]
            (0 until e.sets).map { i ->
                val l = s.log[e.id]?.get(i)
                // Sonradan eklenen sette bir önceki setin kilosu gelir, programa ilk yazılan değil.
                val prev = known?.let { k -> k[i] ?: k.entries.minByOrNull { (n) -> if (n < i) i - n else 1000 + n }?.value }
                SetItem(e, i, l?.kg ?: prev?.kg ?: e.kg, l?.reps ?: prev?.reps ?: e.reps, l?.done == true, l?.pr == true)
            }
        }
    }

    private fun put(day: String, item: SetItem, log: SetLog): AppState {
        val s = sessions[day] ?: Session()
        val ex = (s.log[item.ex.id] ?: emptyMap()) + (item.index to log)
        val started = if (s.startedAt == 0L && log.done) System.currentTimeMillis() else s.startedAt
        return copy(sessions = sessions + (day to s.copy(log = s.log + (item.ex.id to ex), startedAt = started)))
    }

    /** Kilo veya tekrarı değiştirir; aynı hareketin kalan setlerine de taşır. */
    fun adjust(day: String, item: SetItem, kg: Double = item.kg, reps: Int = item.reps): AppState =
        sets(day).filter { it.ex.id == item.ex.id && !it.done && it.index >= item.index }
            .fold(this) { st, x -> st.put(day, x, SetLog(kg.coerceIn(0.0, 999.0), reps.coerceIn(1, 999))) }

    fun isRecord(day: String, item: SetItem): Boolean {
        val b = best[item.ex.name] ?: return false
        fun beats(kg: Double, reps: Int) = better(item.ex.name, item.kg, item.reps, kg, reps)
        return beats(b.kg, b.reps) && sets(day).filter { it.ex.name == item.ex.name && it.done }.all { beats(it.kg, it.reps) }
    }

    fun tick(day: String, item: SetItem) = put(day, item, SetLog(item.kg, item.reps, true, isRecord(day, item)))
    fun untick(day: String, item: SetItem) = put(day, item, SetLog(item.kg, item.reps))

    /** now 0 ise antrenmanın ne zaman bittiği bilinmiyor demektir, süre yazılmaz. */
    fun finish(day: String, now: Long = System.currentTimeMillis()): AppState {
        val plan = planOn(day) ?: return this
        val all = sets(day)
        val done = all.filter { it.done }
        if (done.isEmpty()) return this
        val s = sessions[day] ?: Session()
        var best = best; var lifts = lifts; var lastSets = lastSets
        for (x in done) {
            lastSets = lastSets + (x.ex.id to ((lastSets[x.ex.id] ?: emptyMap()) + (x.index to Lift(x.kg, x.reps))))
            val b = best[x.ex.name]
            if (b == null) best = best + (x.ex.name to Best(x.kg, x.reps, x.kg, day))
            else if (better(x.ex.name, x.kg, x.reps, b.kg, b.reps)) best = best + (x.ex.name to b.copy(kg = x.kg, reps = x.reps, at = day))
            val h = lifts[x.ex.name] ?: emptyMap()
            val t = h[day]
            if (t == null || better(x.ex.name, x.kg, x.reps, t.kg, t.reps)) lifts = lifts + (x.ex.name to (h + (day to Lift(x.kg, x.reps, done.count { it.ex.name == x.ex.name }))))
        }
        val minutes = if (s.startedAt in 1..now) ((now - s.startedAt) / 60000).toInt().coerceIn(1, 300) else 0
        val status = if (s.short || done.size < all.size * .7) Status.SHORT else Status.DONE
        val rec = Record(plan.name, plan.color, status, done.size, all.size, done.filter { Library.unit(it.ex.name) == "tekrar" && !Library.assisted(it.ex.name) }.sumOf { it.kg * it.reps }, done.count { it.pr }, minutes)
        return copy(history = history + (day to rec), best = best, lifts = lifts, lastSets = lastSets, active = null, rest = null)
    }

    /** Gün kapanırken: setlerin en az yarısı yapıldıysa antrenman sayılır. */
    private fun half(day: String) = sets(day).let { l -> val d = l.count { it.done }; d > 0 && d * 2 >= l.size }
    /** Program değişmeden ya da mola başlamadan önce, bugün yapılmış setler kaybolmasın. */
    fun wrap(today: String): AppState {
        val a = active
        val s = if (a != null && half(a)) finish(a, 0) else this
        return (if (s.openOn(today) && s.half(today)) s.finish(today, 0) else s).copy(active = null, rest = null)
    }
    /** Gece yarısını geçen antrenman ortada kesilmesin: başlayalı üç saat olmadıysa gün hâlâ o gün. Telafi de buna girer. */
    fun running(now: Long): Boolean {
        val day = active ?: last
        val from = sessions[day]?.startedAt ?: 0L
        return (active != null || history[day] == null) && from > 0 && now - from in 0 until 3 * 3_600_000L
    }

    /** Gün değiştiyse geçen günleri kapatır: yapılmayan antrenman paslanır, yarısı yapılmış olan kısa sayılır. */
    fun roll(today: String): AppState {
        if (last == today) return this
        if (last.isEmpty()) return copy(last = today)
        if (last > today) {
            // Saat geri alındı: ileri tarihte kendiliğinden kapanan günler yeniden açılır.
            val again = history.filter { (d, r) -> d >= today && (r.status == Status.MISSED || r.status == Status.PAUSED) }.keys
            return copy(last = today, high = maxOf(high, last), reopen = reopen + again, history = history - again, active = active?.takeIf { it < today })
        }
        var st = active?.let { if (half(it)) finish(it, 0) else this } ?: this
        var d = last
        while (d < today) {
            val plan = st.planOn(d)
            // Bir kez kapanmış aralık ikinci kez paslanmaz.
            if (plan != null && st.history[d] == null && (d >= high || d in reopen)) {
                val all = st.sets(d); val done = all.count { it.done }
                st = when {
                    st.pausedOn(d) -> st.copy(history = st.history + (d to Record(plan.name, plan.color, Status.PAUSED, 0, all.size, 0.0)))
                    done > 0 && done * 2 >= all.size -> st.finish(d, 0)
                    all.isEmpty() -> st
                    else -> st.copy(history = st.history + (d to Record(plan.name, plan.color, Status.MISSED, 0, all.size, 0.0)))
                }
            }
            d = plus(d, 1)
        }
        val over = today >= high
        return st.copy(last = today, active = null, rest = null, pause = st.pause?.takeIf { today < it.to }, high = if (over) "" else high, reopen = if (over) emptySet() else reopen.filterTo(HashSet()) { it >= today })
    }

    private fun missed(today: String): String? = plus(today, -1).takeIf { history[it]?.status == Status.MISSED && it !in closed }
    /** Telafi edilebilecek paslı gün. Yalnızca dün, o günün programda hâlâ hareketi varsa. */
    fun rusty(today: String): String? = missed(today)?.takeIf { planOn(it)?.exercises?.isNotEmpty() == true }

    fun startShort(day: String) = copy(active = null, sessions = sessions + (day to Session(short = true)))
    /** Telafiyi başlatır. Zaten sürüyorsa ya da dün birkaç set yapıldıysa o setler durur. */
    fun recover(today: String): AppState {
        val y = rusty(today) ?: return this
        if (active == y) return this
        // Aynı güne iki ağır antrenman yığma: bugün de antrenman varsa telafi kısa olur.
        return copy(active = y, sessions = sessions + (y to (sessions[y] ?: Session()).copy(short = openOn(today), startedAt = 0)), rest = null)
    }
    /** Bugünün antrenmanına geçer. Yarım kalan telafinin setleri durur, sonra dönülebilir. */
    fun startToday() = if (active == null) this else copy(active = null, rest = null)

    fun move(from: String, to: String): AppState {
        val src = moved[from]?.takeIf { it != 0 } ?: weekday(from)
        val s = sessions[from]
        return copy(moved = moved + (from to 0) + (to to src), sessions = if (s == null) sessions else sessions - from + (to to s), rest = null)
    }

    fun pauseFor(today: String, days: Int): AppState {
        val s = wrap(today); val y = s.missed(today)
        val h = if (y == null) s.history else s.history + (y to s.history[y]!!.copy(status = Status.PAUSED))
        return s.copy(history = h, pause = Pause(today, plus(today, days)))
    }
    /** Yeni programa geçer. */
    fun adopt(today: String, plan: Map<Int, Workout>) = wrap(today).let { s -> s.copy(program = plan, own = emptyMap(), onboarded = true, last = today, moved = s.moved.filterKeys { it < today }) }
    /** Programda hareketin kilosu ya da tekrarı değişince: yeni değer gelir, dokunulmayan değer son seferki gibi kalır. */
    fun edited(old: Exercise, new: Exercise): AppState {
        val k = lastSets[old.id] ?: return this
        return when {
            new.kg != old.kg -> copy(lastSets = lastSets - old.id)
            new.reps != old.reps -> copy(lastSets = lastSets + (old.id to k.mapValues { it.value.copy(reps = new.reps) }))
            else -> this
        }
    }

    fun stats(today: String): Stats {
        val recent = (0..27).mapNotNull { history[plus(today, -it)] }.filter { it.status != Status.PAUSED }
        var weeks = 0
        var monday = plus(today, 1 - weekday(today))
        while (true) {
            monday = plus(monday, -7)
            val all = (0..6).mapNotNull { history[plus(monday, it)] }; val w = all.filter { it.status != Status.PAUSED }
            if (all.isNotEmpty() && w.isEmpty()) continue // baştan sona mola: seriyi ne uzatır ne keser
            if (w.isEmpty() || w.any { it.status == Status.MISSED }) break
            weeks++
        }
        return Stats(recent.count { it.status != Status.MISSED }, recent.size, weeks)
    }

    /**
     * Son [days] günün önceki [days] güne göre farkı. Önceki dönemde yapılmamış hareket en son yapıldığı günle, yeni hareket ilk günüyle karşılaştırılır.
     * Yüzde tek tekrarda kaldırılabilecek kilonun tahmininden (Epley) gelir, böylece aynı kiloda artan tekrar da sayılır.
     */
    fun gains(today: String, days: Int): Gains {
        val start = plus(today, 1 - days); val before = plus(start, -days); val me = weightNow(today) ?: 70.0
        fun best(n: String, l: Collection<Lift>) = l.reduceOrNull { a, b -> if (better(n, b.kg, b.reps, a.kg, a.reps)) b else a }
        val used = lifts.filterKeys { Library.find(it)?.k !in setOf("kardiyo", "esneme") }
        val moves = used.mapNotNull { (n, all) ->
            val now = all.filterKeys { it in start..today }; val to = best(n, now.values) ?: return@mapNotNull null
            val old = all.filterKeys { it < start }
            val from = best(n, old.filterKeys { it >= before }.values) ?: old.maxByOrNull { it.key }?.value ?: now.minBy { it.key }.value.takeIf { now.size > 1 } ?: return@mapNotNull null
            // Ağırlıksız ve destekli hareketlerde kaldırılan, vücudun kendisidir.
            val help = Library.assisted(n); val own = if (help || from.kg == 0.0 || to.kg == 0.0) me else 0.0
            fun power(l: Lift) = (own + if (help) -l.kg else l.kg).coerceAtLeast(1.0) * (1 + l.reps / 30.0)
            Gain(n, from, to, if (Library.unit(n) == "tekrar") (power(to) / power(from) - 1) * 100 else null)
        }.sortedWith(compareByDescending<Gain> { it.percent ?: 0.0 }.thenBy { moveName(it.name) })
        val ids = program.values.flatMap { it.exercises }.groupBy({ it.name }, { it.id })
        fun sets(names: Set<String>, from: String, to: String): Int? {
            var sum = 0
            for (n in names) for ((d, l) in used.getValue(n)) if (d in from..to) {
                val c = if (l.sets > 0) l.sets else ids[n].orEmpty().distinct().sumOf { id -> sessions[d]?.log?.get(id)?.values?.count { it.done } ?: 0 }
                if (c == 0) return null
                sum += c
            }
            return sum
        }
        val muscles = used.keys.groupBy { Library.find(it)?.k }.mapNotNull { (k, l) ->
            if (k == null || l.none { n -> used.getValue(n).keys.any { it in start..today } }) return@mapNotNull null
            MuscleGain(k, sets(l.toSet(), start, today), sets(l.toSet(), before, plus(start, -1)), moves.filter { it.name in l }.mapNotNull { it.percent }.mean())
        }.filter { it.sets != null || it.percent != null }.sortedBy { Library.names.keys.indexOf(it.muscle) }
        val w = weights.filterKeys { it <= today }; val now = w.filterKeys { it >= start }.maxByOrNull { it.key }?.value
        val then = (w.filterKeys { it < start }.maxByOrNull { it.key } ?: w.minByOrNull { it.key }.takeIf { w.size > 1 })?.value
        return Gains(moves, muscles, if (now == null || then == null) null else now - then)
    }

    /** Gece yarısından sonra içilen protein, yeni günün değil biten antrenmanın proteinidir. */
    fun proteinDay(today: String, hour: Int): String {
        val y = plus(today, -1); val r = history[y]?.status
        return if (hour < 4 && history[today] == null && (r == Status.DONE || r == Status.SHORT) && supplements[y]?.protein != true) y else today
    }

    fun take(day: String, creatine: Boolean, on: Boolean, reminded: Boolean = true): AppState {
        val x = supplements[day] ?: Supplements()
        return copy(supplements = supplements + (day to if (creatine) x.copy(creatine = on) else x.copy(protein = on)), snooze = if (on && reminded) snooze - (if (creatine) "CREATINE" else "PROTEIN") else snooze)
    }

    /** İlk sürümdeki kayıtları yeni hareket adlarına ve sürelere taşır. */
    fun upgrade(): AppState {
        val a = "Eğimli dumbbell press"; val b = "Eğimli dambıl press"
        fun fix(e: Exercise) = when { e.name == a -> e.copy(name = b); e.name == "Plank" && e.reps == 1 -> e.copy(reps = 40); else -> e }
        fun <T> Map<String, T>.moved() = if (a in this) this - a + (b to (this[b] ?: getValue(a))) else this
        return copy(program = program.mapValues { (_, w) -> w.copy(exercises = w.exercises.map(::fix)) }, best = best.moved(), lifts = lifts.moved())
    }

    fun weightNow(today: String) = weights.keys.filter { it <= today }.maxOrNull()?.let { weights[it] }
}

/** Bu set ötekinden iyi mi? Destekli hareketlerde yazılan kilo makinenin yardımıdır, azı daha iyidir. */
fun better(name: String, kg: Double, reps: Int, thanKg: Double, thanReps: Int) =
    if (kg == thanKg) reps > thanReps else if (Library.assisted(name)) kg < thanKg else kg > thanKg

fun date(s: String): LocalDate = LocalDate.parse(s)
fun plus(day: String, n: Int): String = date(day).plusDays(n.toLong()).toString()
fun weekday(day: String): Int = date(day).dayOfWeek.value
fun daysBetween(a: String, b: String) = ChronoUnit.DAYS.between(date(a), date(b))

object Plans {
    private fun e(n: String, s: Int, r: Int, kg: Double) = Exercise(n, s, r, kg)
    private fun push() = Workout("Göğüs + Triceps", PlateColor.RED, listOf(e("Bench press", 4, 8, 40.0), e("Eğimli dambıl press", 4, 10, 14.0), e("Cable fly", 3, 12, 10.0), e("Dips", 3, 10, 0.0), e("Triceps pushdown", 4, 12, 20.0)))
    private fun pull() = Workout("Sırt + Biceps", PlateColor.BLUE, listOf(e("Barfiks", 4, 8, 0.0), e("Barbell row", 4, 8, 40.0), e("Lat pulldown", 3, 10, 40.0), e("Face pull", 3, 15, 15.0), e("Hammer curl", 3, 12, 10.0)))
    private fun legs() = Workout("Bacak", PlateColor.YELLOW, listOf(e("Squat", 4, 6, 50.0), e("Leg press", 4, 10, 80.0), e("Romanian deadlift", 3, 10, 40.0), e("Leg curl", 3, 12, 30.0), e("Calf raise", 4, 15, 40.0)))
    private fun shoulders() = Workout("Omuz + Kol", PlateColor.GREEN, listOf(e("Omuz press", 4, 8, 25.0), e("Yana açış", 4, 12, 7.5), e("Barbell curl", 4, 10, 20.0), e("Skull crusher", 3, 12, 15.0)))
    private fun full(n: String, c: PlateColor, a: String) = Workout("Tüm vücut $n", c, listOf(e("Squat", 3, 8, 40.0), e(a, 3, 8, 30.0), e("Lat pulldown", 3, 10, 35.0), e("Plank", 3, 40, 0.0)))

    fun threeDay() = mapOf(1 to full("A", PlateColor.RED, "Bench press"), 3 to full("B", PlateColor.BLUE, "Omuz press"), 5 to full("C", PlateColor.YELLOW, "Eğimli dambıl press"))
    fun fourDay() = mapOf(1 to push(), 2 to pull(), 4 to legs(), 5 to shoulders())

    /** Sekiz haftalık örnek geçmiş: uygulamayı dolu görmek için. Dünkü antrenman özellikle kaçırılmış. */
    fun sample(today: String, settings: Settings): AppState {
        val w = weekday(today)
        fun wd(o: Int) = (w - 1 + o + 70) % 7 + 1
        val program = mapOf(wd(0) to scale(push(), 1.5), wd(-1) to scale(shoulders(), 1.5), wd(-3) to scale(pull(), 1.4), wd(-5) to scale(legs(), 1.7))
        var st = AppState(last = today, onboarded = true, sample = true, program = program, settings = settings.copy(goalKg = 80.0))
        val hist = LinkedHashMap<String, Record>(); val best = HashMap<String, Best>(); val lifts = HashMap<String, Map<String, Lift>>()
        val supp = HashMap<String, Supplements>(); val bw = HashMap<String, Double>()
        for (o in -55..-1) {
            val k = plus(today, o); val p = program[weekday(k)]
            supp[k] = Supplements(o % 6 != 0, p != null && o != -1)
            if (o % 4 == -3) bw[k] = ((74.2 + 2.9 * (o + 55) / 54 + sin(o.toDouble()) * .35) * 10).roundToInt() / 10.0
            if (p == null) continue
            if (o == -1 || o == -19 || o == -40) { hist[k] = Record(p.name, p.color, Status.MISSED, 0, p.setCount, 0.0); continue }
            val short = o == -29
            var n = 0; var vol = 0.0; var prs = 0
            for ((i, e) in (if (short) p.exercises.take(3) else p.exercises).withIndex()) {
                val from = if (i < 2) floor(e.kg * .8 / 2.5) * 2.5 else e.kg
                val kg = from + floor((e.kg - from) * ((o + 55) / 45.0).coerceAtMost(1.0) / 2.5) * 2.5
                val c = if (short) 2 else e.sets
                n += c; vol += c * e.reps * kg
                lifts[e.name] = (lifts[e.name] ?: emptyMap()) + (k to Lift(kg, e.reps, c))
                val b = best[e.name]
                if (b == null) best[e.name] = Best(kg, e.reps, kg, k) else if (kg > b.kg) { prs++; best[e.name] = b.copy(kg = kg, at = k) }
            }
            hist[k] = Record(p.name, p.color, if (short) Status.SHORT else Status.DONE, n, p.setCount, vol, prs, if (short) 14 else 48 + (o * 7 and 15))
        }
        st = st.copy(history = hist, best = best, lifts = lifts, supplements = supp + (today to Supplements(creatine = true)), weights = bw)
        repeat(7) { st = st.tick(today, st.sets(today).first { !it.done }) }
        return st
    }

    private fun scale(w: Workout, f: Double) = w.copy(exercises = w.exercises.map { it.copy(kg = (it.kg * f / 2.5).roundToInt() * 2.5) })
}
