package com.rustproof.app

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import kotlin.math.floor

enum class Level(val label: String, val note: String) { NEW("Yeni", "6 aydan az"), MID("Orta", "6 ay ile 2 yıl arası"), PRO("İleri", "2 yıldan fazla") }
enum class Goal(val key: String, val label: String, val note: String) { MUSCLE("kas", "Kas", "Orta ağırlık, 8-12 tekrar"), STRENGTH("guc", "Güç", "Ağır, az tekrar"), FIT("form", "Form", "Kasını korur, sonunda yürüyüş var") }
enum class Gear(val key: String, val label: String, val note: String) { GYM("salon", "Salon", "Halter, makine ve kablo"), DUMBBELL("dambil", "Dambıl", "Dambıl ve sehpa"), BODY("vucut", "Aletsiz", "Vücut ağırlığı, barfiks ve row için bar") }

/** Fotoğraftan ölçülen oranlar: uyluk ve kolun gövdeye oranı. */
@Serializable data class Ratios(val leg: Double, val arm: Double)
/** Program oluştururken verilen cevaplar. Boy ve kilo ayrı durur, onları Gelişim ekranı da kullanır. */
@Serializable data class Profile(
    val level: Level = Level.NEW, val goal: Goal = Goal.MUSCLE, val gear: Gear = Gear.GYM, val days: Set<Int> = setOf(1, 3, 5),
    val spanCm: Int? = null, val legCm: Int? = null, val photo: Ratios? = null,
)

@Serializable class Scheme(val set: List<Int>, @SerialName("tekrar") val reps: Int)
@Serializable class DayPlan(val ad: String, val renk: PlateColor, val y: List<String>)
@Serializable class Split(val id: String, val ad: String, val n: String, val yer: List<String>, val gun: Map<Int, List<DayPlan>>) {
    val counts get() = gun.keys.sorted()
}
/** tools/program/build.py çıktısı. Web sürümü de aynı veriyi okur. */
@Serializable class PlanData(
    val ek: Int, val yuva: Map<String, Map<String, List<String>>>, val beden: Map<String, Map<String, Map<String, List<String>>>>,
    val tur: List<Split>, val sema: Map<String, Map<String, Scheme>>, val kat: Map<String, List<Double>>, val es: Map<String, String>,
    val soz: Map<String, String>, val sinif: Map<String, String>, val yazim: Map<String, String>,
)

/** Kullanılmadan önce gösterilen program. notes: hareket kimliği -> kullanıcının yazdığı ad. */
class Draft(val title: String, val why: List<String>, val program: Map<Int, Workout>, val notes: Map<String, String> = emptyMap(), val split: String? = null, val written: Boolean = false, val own: Boolean = false) {
    /** Yazılan adı taşıyan bütün satırları verilen harekete çevirir. Gün adını biz koyduysak o da yenilenir. */
    fun named(typed: String, move: String, best: Map<String, Best>): Draft {
        val key = Names.key(typed); val hit = program.values.flatMap { it.exercises }.filter { e -> notes[e.id]?.let { Names.key(it.ifEmpty { e.name }) == key } == true }.map { it.id }.toSet()
        val p = program.mapValues { (_, w) ->
            if (w.exercises.none { it.id in hit }) w else {
                val ex = w.exercises.map { if (it.id in hit) it.copy(name = move, kg = if (it.kg == 0.0) Library.starter(move, best[move]).kg else it.kg) else it }
                w.copy(name = if (w.name == PlanText.name(w.exercises) || Regex("Antrenman [A-G]").matches(w.name)) PlanText.name(ex) ?: w.name else w.name, exercises = ex)
            }
        }
        val n = notes + hit.associateWith { typed }; val odd = n.values.count { it.isEmpty() }
        return Draft(title, why.mapNotNull { if ("kütüphanede yok" in it) if (odd > 0) "$odd hareket kütüphanede yok, yazdığın adla eklendi." else null else it }, p, n, split, written, own)
    }
}

object Builder {
    val data: PlanData by lazy { Json { ignoreUnknownKeys = true }.decodeFromString(PlanData.serializer(), App.ctx.assets.open("programlar.json").use { it.readBytes().decodeToString() }) }
    fun split(id: String) = data.tur.first { it.id == id }

    fun spread(n: Int): List<Int> = when (n) { 1 -> listOf(1); 2 -> listOf(1, 4); 3 -> listOf(1, 3, 5); 4 -> listOf(1, 2, 4, 5); 5 -> listOf(1, 2, 3, 5, 6); 6 -> (1..6).toList(); else -> (1..7).toList() }
    /** Haftanın günleri halka gibi: pazar ile pazartesi de art arda sayılır. */
    fun inRow(days: Set<Int>): Int = (1..7).maxOf { s -> (0..6).takeWhile { (s - 1 + it) % 7 + 1 in days }.size }

    /** Vücut ölçüsünün anlattıkları. Ölçü yoksa fotoğraftaki orana bakar; sınıra yakın değerler sonuç vermez. */
    fun traits(cm: Int?, kg: Double?, p: Profile): Set<String> = buildSet {
        val span = if (cm != null && p.spanCm != null) p.spanCm.toDouble() / cm else null
        val leg = if (cm != null && p.legCm != null) p.legCm.toDouble() / cm else null
        when { span != null -> { if (span >= 1.04) add("uzunkol"); if (span <= .97) add("kisakol") }
            p.photo != null -> { if (p.photo.arm >= 1.32) add("uzunkol"); if (p.photo.arm <= .98) add("kisakol") } }
        when { leg != null -> { if (leg >= .48) add("uzunbacak"); if (leg <= .43) add("kisabacak") }
            p.photo != null -> { if (p.photo.leg >= .97) add("uzunbacak"); if (p.photo.leg <= .74) add("kisabacak") } }
        if (cm != null && kg != null && Bmi(kg, cm).value >= 30) add("agir")
    }

    /** Seçilen gün sayısına ve yere uyan türler. */
    fun fits(p: Profile) = data.tur.filter { p.gear.key in it.yer && (p.days.size in it.gun || (p.days.size == 1 && it.id == "tum")) }

    fun recommend(p: Profile): String {
        val n = p.days.size; val strong = p.goal == Goal.STRENGTH && p.gear == Gear.GYM
        val id = when {
            n <= 2 -> "tum"
            n == 3 -> if (inRow(p.days) >= 3 && p.gear != Gear.BODY) "icb" else if (strong) "guc" else "tum"
            n == 4 -> if (strong) "guc" else "ustalt"
            n == 5 -> "karma"
            else -> "icb"
        }
        return if (fits(p).any { it.id == id }) id else fits(p).firstOrNull()?.id ?: "tum"
    }

    fun why(id: String, p: Profile, cm: Int?, kg: Double?): List<String> = buildList {
        val n = p.days.size
        if (id == recommend(p)) add(when (id) {
            "tum" -> "Haftada $n günde her kası sık çalıştırmanın en iyi yolu tüm vücut."
            "ustalt" -> "4 günde her kas haftada iki kez çalışır, arada dinlenir."
            "icb" -> if (n == 3) "Günlerin art arda. Kaslar ayrıldığı için dinlenmeye zaman kalır." else "6 günde her kas haftada iki kez çalışır."
            "karma" -> "5 günde her kas haftada iki kez çalışır, tek bir güne yığılmaz."
            else -> "Hedefin güç olduğu için squat, bench, deadlift ve press üzerine kurulu."
        }) else add(split(id).n)
        val t = traits(cm, kg, p)
        if (p.gear == Gear.GYM) {
            if ("uzunbacak" in t && !(id == "guc")) add("Bacakların uzun: squat yerine gövden dik kalan hareketler öne alındı.")
            if ("kisabacak" in t) add("Bacakların kısa: squat sana rahat gelir.")
            if ("uzunkol" in t) add(if (id == "guc") "Kolların uzun: deadlift sana rahat gelir." else "Kolların uzun: itişte dambıl öne alındı.")
            if ("kisakol" in t && id != "guc" && p.level != Level.NEW) add("Kolların kısa: yerden deadlift yerine Romanian deadlift seçildi.")
        }
        if ("agir" in t) add("Barfiks ve şınavın kolay halleri seçildi.")
        if (p.level == Level.NEW && n >= 5) add("Yeni başlıyorsan 3 gün tüm vücut daha iyi toparlatır. Gün azaltmanı öneririm.")
        if (cm != null && kg != null) { val b = Bmi(kg, cm).value
            if (b >= 27 && p.level == Level.NEW && p.goal != Goal.FIT) add("Vücut kitle indeksin ${num(b)}. Yağ yakmak istiyorsan hedefi Form yap.")
            if (b < 18.5 && p.goal == Goal.FIT) add("Vücut kitle indeksin ${num(b)}. Hedefi Kas yapmak daha uygun.") }
    }

    fun build(id: String, p: Profile, cm: Int?, kg: Double?, best: Map<String, Best> = emptyMap()): Map<Int, Workout> {
        val s = split(id); val days = p.days.sorted(); val lv = p.level.ordinal; val t = traits(cm, kg, p)
        val plan = s.gun[days.size] ?: s.gun.getValue(s.counts.first()).take(days.size)
        return days.zip(plan).associate { (w, d) ->
            val used = LinkedHashMap<String, String>()
            for (slot in d.y) {
                val x = slot.split(':')
                if (used.size == 6 + lv - (if (lv == 0 && days.size > 4) 1 else 0)) break
                val list = if (x.size > 3) listOf(x[3]) else options(x[0], p.gear, p.level, t)
                val at = x[1].toInt()
                list.indices.map { list[(at + it) % list.size] }.firstOrNull { it !in used }?.let { used[it] = x[2] }
            }
            // Kuvveti fazla yağ üretmez: ağırlık hesabı normal kilonun üst sınırını aşmaz.
            val base = (kg ?: 60.0).coerceAtMost(if (cm != null) 25.0 * cm / 100 * cm / 100 else 85.0)
            val ex = used.map { (n, role) -> exercise(n, role, p, id == "guc" || days.size <= data.ek, days.size, base, best[n]) }
            w to Workout(d.ad, d.renk, if (p.goal == Goal.FIT) ex + Exercise("Tempolu yürüyüş", 1, 15, 0.0) else ex)
        }
    }

    private fun options(slot: String, gear: Gear, lv: Level, traits: Set<String>): List<String> {
        for (t in listOf("agir", "uzunbacak", "uzunkol", "kisakol")) if (t in traits && !(lv == Level.NEW && slot == "kalca")) // yeni başlayana deadlift öne alınmaz
             data.beden[t]?.get(gear.key)?.get(slot)?.let { return it }
        val y = data.yuva.getValue(slot)
        return (if (lv == Level.NEW) y[gear.key + "_yeni"] else null) ?: y[gear.key].orEmpty()
    }

    private fun exercise(n: String, role: String, p: Profile, extra: Boolean, days: Int, kg: Double, best: Best?): Exercise {
        val sc = data.sema.getValue(p.goal.key).getValue(role); val lv = p.level.ordinal; val m = Library.find(n)
        val sets = if (p.level == Level.NEW && days > 4) 2 else sc.set[lv] + if (role == "m" && p.level == Level.MID && extra) 1 else 0
        val reps = when {
            m?.u == "sn" -> listOf(20, 30, 45)[lv]
            m?.q == "Vücut ağırlığı" && m.k == "sirt" && n != "Ters row" -> listOf(5, 6, 8)[lv]
            m?.q == "Vücut ağırlığı" -> listOf(8, 12, 15)[lv]
            else -> sc.reps
        }
        // Rekor varsa ondan hesaplanan ağırlık, yoksa vücut ağırlığına göre bilerek hafif bir başlangıç.
        val rate = data.kat[n]
        val raw = when { rate == null -> 0.0; best != null && best.kg > 0 -> best.kg * (1 + best.reps / 30.0) / (1 + (reps + 2) / 30.0); else -> rate[lv] * kg }
        return Exercise(n, sets, reps, if (rate == null) 0.0 else round(raw, m?.q, m?.k))
    }

    /** Spor salonunda gerçekten takılabilen ağırlığa indirir. */
    fun round(kg: Double, gear: String?, muscle: String? = null): Double = when (gear) {
        "Dambıl" -> if (kg < 10) floor(kg).coerceAtLeast(2.0) else floor(kg / 2) * 2
        "Halter", "Smith" -> (floor(kg / 2.5) * 2.5).coerceAtLeast(if (muscle == "biceps" || muscle == "triceps") 10.0 else 20.0)
        "EZ bar" -> (floor(kg / 2.5) * 2.5).coerceAtLeast(10.0)
        else -> (floor(kg / 2.5) * 2.5).coerceAtLeast(2.5)
    }

    private val BIG = listOf("gogus", "sirt", "omuz", "onbacak", "arkabacak", "kalca", "biceps", "triceps", "karin", "baldir")
    /** Büyük kasların haftalık set sayısı; hiç çalışmayan da 0 ile listede. */
    fun weekly(p: Map<Int, Workout>): List<Pair<String, Double>> {
        val n = HashMap<String, Double>()
        for (e in p.values.flatMap { it.exercises }) Library.find(e.name)?.let { m -> n.merge(m.k, e.sets.toDouble(), Double::plus); for (y in m.y) n.merge(y, e.sets / 2.0, Double::plus) }
        return if (n.isEmpty()) emptyList() else BIG.map { Library.muscles.getValue(it) to (n[it] ?: 0.0) }
    }

    fun draft(id: String?, p: Profile, st: AppState, extra: List<String> = emptyList()): Draft {
        val pick = id ?: recommend(p); val cm = st.settings.heightCm; val kg = st.weightNow(Store.today)
        return Draft(split(pick).ad, extra + why(pick, p, cm, kg), build(pick, p, cm, kg, st.best), split = pick)
    }
}
