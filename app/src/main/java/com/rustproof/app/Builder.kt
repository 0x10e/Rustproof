package com.rustproof.app

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import kotlin.math.floor

enum class Level(private val tr: String, private val not: String) { NEW("Yeni", "6 aydan az"), MID("Orta", "6 ay ile 2 yıl arası"), PRO("İleri", "2 yıldan fazla"); val label get() = tx(tr); val note get() = tx(not) }
enum class Goal(val key: String, private val tr: String, private val not: String) { MUSCLE("kas", "Kas", "Orta ağırlık, 8-12 tekrar"), STRENGTH("guc", "Güç", "Ağır, az tekrar"), FIT("form", "Form", "Kasını korur, sonunda yürüyüş var"); val label get() = tx(tr); val note get() = tx(not) }
enum class Gear(val key: String, private val tr: String, private val not: String) { GYM("salon", "Salon", "Halter, makine ve kablo"), DUMBBELL("dambil", "Dambıl", "Dambıl ve sehpa"), BODY("vucut", "Aletsiz", "Vücut ağırlığı. Barfiks ve row için bar gerekir"); val label get() = tx(tr); val note get() = tx(not) }

enum class Sex(private val tr: String) { FEMALE("Kadın"), MALE("Erkek"), NONE("Belirtmem"); val label get() = tx(tr) }
enum class Sore(val key: String, private val tr: String, private val not: String) { KNEE("diz", "Diz", "Squat ve lunge çıkar"), BACK("bel", "Bel", "Yerden ve öne eğilerek çekiş çıkar"), SHOULDER("omuz", "Omuz", "Baş üstü itiş çıkar"); val label get() = tx(tr); val note get() = tx(not) }

/** Fotoğraftan ölçülen oranlar: uyluk ve kolun gövdeye oranı. */
@Serializable data class Ratios(val leg: Double, val arm: Double)
/** Program oluştururken verilen cevaplar. Boy ve kilo ayrı durur, onları Gelişim ekranı da kullanır. */
@Serializable data class Profile(
    val level: Level = Level.NEW, val goal: Goal = Goal.MUSCLE, val gear: Gear = Gear.GYM, val days: Set<Int> = setOf(1, 3, 5),
    val spanCm: Int? = null, val legCm: Int? = null, val photo: Ratios? = null,
    val age: Int? = null, val sex: Sex = Sex.NONE, val sore: Set<Sore> = emptySet(), /** Bir antrenmana ayrılan süre, 0 ise sınır yok. */ val minutes: Int = 0,
) {
    val young get() = age != null && age < 18
    val old get() = age != null && age >= 65
}

@Serializable class Scheme(val set: List<Int>, @SerialName("tekrar") val reps: Int)
@Serializable class DayPlan(val ad: String, val renk: PlateColor, val y: List<String>)
@Serializable class Split(val id: String, @SerialName("ad") private val tr: String, @SerialName("n") private val not: String, val yer: List<String>, val gun: Map<Int, List<DayPlan>>) {
    val ad get() = tx(tr)
    val n get() = tx(not)
    val counts get() = gun.keys.sorted()
}
/** tools/program/build.py çıktısı. Web sürümü de aynı veriyi okur. */
@Serializable class PlanData(
    val ek: Int, val yuva: Map<String, Map<String, List<String>>>, val beden: Map<String, Map<String, Map<String, List<String>>>>,
    val tur: List<Split>, val sema: Map<String, Map<String, Scheme>>, val kat: Map<String, List<Double>>, val hafif: Map<String, List<String>>, val kacin: Map<String, List<String>>, val yedek: Map<String, Map<String, List<String>>>, val es: Map<String, String>,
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
        val n = notes + hit.associateWith { typed }
        return Draft(title, why.mapNotNull { if (it == missing(notes)) missing(n) else it }, p, n, split, written, own)
    }
}

/** Kütüphanede bulunamayan hareketlerin notu, hepsi bulunduysa null. */
fun missing(notes: Map<String, String>) = notes.values.count { it.isEmpty() }.let { if (it > 0) tx("{0} hareket kütüphanede yok, yazdığın adla eklendi.", it) else null }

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

    /** Yazıyla istenen tür, yer ve gün sayısı bir araya gelmiyorsa nedenini söyler. */
    fun refuse(id: String?, p: Profile): String? {
        val s = id?.let(::split); val where = when (p.gear) { Gear.GYM -> tx("salonda"); Gear.DUMBBELL -> tx("dambılla"); Gear.BODY -> tx("aletsiz") }
        if (s != null && p.gear.key !in s.yer) return tx("{0} programı {1} olmuyor. Başka bir tür dene.", s.ad, where)
        val n = if (s != null) s.counts else data.tur.filter { p.gear.key in it.yer }.flatMap { it.counts }.distinct().sorted()
        val list = if (n.size > 1) n.dropLast(1).joinToString(", ") + tx(" ya da ") + n.last() else n.joinToString()
        return if (p.days.size in n || p.days.size == 1 && (s == null || s.id == "tum")) null else tx("{0} haftada {1} gün olur. Gün sayısını değiştir.", s?.let { tx("{0} programı", it.ad) } ?: tx("{0} program", where).replaceFirstChar { it.uppercaseChar() }, list)
    }

    fun recommend(p: Profile): String {
        val n = p.days.size; val strong = p.goal == Goal.STRENGTH && p.gear == Gear.GYM && p.sore.isEmpty() && !p.young && !p.old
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
            "tum" -> tx("Haftada {0} günde her kası sık çalıştırmanın en iyi yolu tüm vücut.", n)
            "ustalt" -> tx("4 günde her kas haftada iki kez çalışır, arada dinlenir.")
            "icb" -> if (n == 3) tx("Günlerin art arda. Kaslar ayrıldığı için dinlenmeye zaman kalır.") else tx("6 günde her kas haftada iki kez çalışır.")
            "karma" -> tx("5 günde her kas haftada iki kez çalışır, tek bir güne yığılmaz.")
            else -> tx("Hedefin güç olduğu için squat, bench, deadlift ve press üzerine kurulu.")
        }) else add(split(id).n)
        val t = traits(cm, kg, p)
        // Ölçü, seçilen hareketleri gerçekten değiştirdiyse söylenir.
        fun changed(k: String) = k in t && picks(id, p, t) != picks(id, p, t - k)
        if (p.gear == Gear.GYM) {
            if (changed("uzunbacak")) add(tx("Bacakların uzun: squat yerine gövden dik kalan hareketler öne alındı."))
            if ("kisabacak" in t && Sore.KNEE !in p.sore && Sore.BACK !in p.sore) add(tx("Bacakların kısa: squat sana rahat gelir."))
            if (id == "guc" && "uzunkol" in t && Sore.BACK !in p.sore) add(tx("Kolların uzun: deadlift sana rahat gelir.")) else if (changed("uzunkol")) add(tx("Kolların uzun: itişte dambıl öne alındı."))
            if (changed("kisakol")) add(tx("Kolların kısa: yerden deadlift yerine Romanian deadlift seçildi."))
        }
        if (changed("agir")) add(tx("Barfiks ve şınavın kolay halleri seçildi."))
        for (s in Sore.entries) if (s in p.sore && picks(id, p, t) != picks(id, p.copy(sore = p.sore - s), t)) add(when (s) {
            Sore.KNEE -> tx("Dizin için dizi çok büken squat ve lunge gibi hareketler çıkarıldı.")
            Sore.BACK -> tx("Belin için beli yoran çekiş ve squatlar çıkarıldı.")
            Sore.SHOULDER -> tx("Omzun için baş üstü itişler ve omzu zorlayan hareketler çıkarıldı.")
        })
        if (p.sore.isNotEmpty()) add(tx("Hareket ağrı yaparsa bırak. Ağrın sürüyorsa doktora görün."))
        if (p.young) add(tx("18 yaşından küçüksün: ağırlıklar hafif tutuldu. En ağır tek tekrarı deneme, yanında bir antrenör ya da yetişkin olsun."))
        else if (p.old) add(tx("65 yaş ve üstü için hafif başlangıç ve daha kolay hareketler seçildi. Başlamadan önce doktoruna danış."))
        else if (p.age != null && p.age >= 50) add(tx("50 yaş ve üstü için ağırlıklar daha hafif başlar. Isınmaya 10 dakika ayır."))
        if (p.sex == Sex.FEMALE) add(tx("Başlangıç ağırlıkları kadınlara göre ayarlandı."))
        if (p.minutes > 0 && build(id, p, cm, kg).values.map { w -> w.exercises.map { it.name to it.sets } } != build(id, p.copy(minutes = 0), cm, kg).values.map { w -> w.exercises.map { it.name to it.sets } }) add(tx("Antrenmanlar yaklaşık {0} dakikaya sığsın diye kısaltıldı.", p.minutes))
        if (p.level == Level.NEW && n >= 5) add(tx("Yeni başlıyorsan 3 gün tüm vücut daha iyi toparlatır. Gün azaltmanı öneririm."))
        // Yetişkin sınırları çocuk ve gençlere uymaz.
        if (cm != null && kg != null && !p.young) { val b = Bmi(kg, cm).value
            if (b >= 27 && p.level == Level.NEW && p.goal != Goal.FIT) add(tx("Vücut kitle indeksin {0}. Yağ yakmak istiyorsan hedefi Form yap.", num(b)))
            if (b < 18.5 && p.goal == Goal.FIT) add(tx("Vücut kitle indeksin {0}. Hedefi Kas yapmak daha uygun.", num(b))) }
    }

    /** Güç programında art arda gelen iki güne bench ile deadlift düşer; squat tek kalan günde, deadlift ondan önceki gün olmaz. */
    private fun order(id: String, days: List<Int>, plan: List<DayPlan>): List<DayPlan> {
        if (id != "guc" || days.size != 3) return plan
        val (squat, dead, bench) = plan; val next = days.indices.filter { (days[(it + 1) % 3] - days[it] + 7) % 7 == 1 }
        if (next.isEmpty()) return plan
        val from = if (next.size == 1) next[0] else next.first { (it + 2) % 3 !in next }
        val seq = if (next.size == 1) listOf(bench, dead, squat) else listOf(squat, bench, dead)
        return days.indices.map { seq[(it - from + 3) % 3] }
    }
    /** Her günün hareketleri: ad -> rol. Şablonda sondaki ilk elenir, kalanlar büyükten küçüğe dizilir. */
    private fun picks(id: String, p: Profile, t: Set<String>): List<Pair<DayPlan, Map<String, String>>> {
        val s = split(id); val n = p.days.size; val lv = p.level.ordinal
        val plan = order(id, p.days.sorted(), s.gun[n] ?: s.gun.getValue(s.counts.first()).take(n))
        return plan.map { d ->
            val used = LinkedHashMap<String, String>()
            for (slot in d.y) {
                val x = slot.split(':')
                if (used.size == 6 + lv - (if (lv == 0 && n > 4) 1 else 0)) break
                val list = if (x.size > 3 && x[3] !in avoid(p)) listOf(x[3]) else options(x[0], p, t)
                val at = x[1].toInt()
                list.indices.map { list[(at + it) % list.size] }.firstOrNull { it !in used }?.let { used[it] = x[2] }
            }
            while (p.minutes > 0 && used.size > 3 && time(used.values.map { sets(it, p, id == "guc" || n <= data.ek, n) }, p) > p.minutes) used.remove(used.keys.last())
            d to used.entries.sortedBy { "msi".indexOf(it.value) }.associate { it.key to it.value }
        }
    }

    private fun avoid(p: Profile): Set<String> = p.sore.flatMap { data.kacin.getValue(it.key) }.toSet()
    private fun sets(role: String, p: Profile, extra: Boolean, days: Int) = if (p.level == Level.NEW && days > 4) 2 else data.sema.getValue(p.goal.key).getValue(role).set[p.level.ordinal] + if (role == "m" && p.level == Level.MID && extra) 1 else 0
    private fun walk(p: Profile) = if (p.minutes == 30) 10 else 15
    /** Antrenmanın yaklaşık dakikası: ısınma 5, set başına dinlenmeyle 2,25, alet değiştirme 1. */
    private fun time(sets: List<Int>, p: Profile) = 5 + sets.sumOf { it * 2.25 + 1 } + if (p.goal == Goal.FIT) walk(p) else 0
    /** Rekoru olmayan harekette başlangıç ağırlığının yaş ve cinsiyete göre payı. Destekli harekette zayıf olana daha çok yardım gerekir. */
    private fun rate(n: String, p: Profile): Double? {
        val r = data.kat[n]?.get(p.level.ordinal) ?: return null
        val f = (if (p.sex != Sex.FEMALE) 1.0 else if (Library.find(n)?.k in setOf("onbacak", "arkabacak", "kalca", "baldir")) .8 else .65) * (if (p.old) .7 else if (p.young) .8 else if (p.age != null && p.age >= 50) .85 else 1.0)
        return if (Library.assisted(n)) (r / f).coerceAtMost(.8) else r * f
    }

    fun build(id: String, p: Profile, cm: Int?, kg: Double?, best: Map<String, Best> = emptyMap()): Map<Int, Workout> {
        val days = p.days.sorted(); val no = avoid(p)
        // Kuvveti fazla yağ üretmez: ağırlık hesabı normal kilonun üst sınırını aşmaz.
        val base = (kg ?: 60.0).coerceAtMost(if (cm != null) 25.0 * cm / 100 * cm / 100 else 85.0)
        return days.zip(picks(id, p, traits(cm, kg, p))).associate { (w, pick) ->
            val (d, used) = pick; val taken = used.keys.toHashSet()
            val ex = used.map { (n, role) ->
                // Boş bar bile ağır gelecekse aynı işi yapan daha hafif hareket gelir.
                val low = (best[n]?.kg ?: 0.0) <= 0 && rate(n, p).let { it != null && it * base < 16 }
                val name = (if (low) data.hafif[n]?.firstOrNull { it !in taken && it !in no } else null) ?: n; taken += name
                exercise(name, role, p, id == "guc" || days.size <= data.ek, days.size, base, best[name])
            }.toMutableList()
            while (p.minutes > 0 && time(ex.map { it.sets }, p) > p.minutes) { val i = ex.indices.reversed().maxBy { ex[it].sets }; if (ex[i].sets <= 2) break; ex[i] = ex[i].copy(sets = ex[i].sets - 1) }
            // Güne adını veren hareket ağrı yüzünden çıktıysa gün yeniden adlandırılır.
            val name = if (d.y.any { s -> s.split(':').getOrNull(3) in no }) PlanText.name(ex) ?: d.ad else d.ad
            w to Workout(name, d.renk, if (p.goal == Goal.FIT) ex + Exercise(if (p.gear == Gear.GYM) "Tempolu yürüyüş" else "Açık hava yürüyüşü", 1, walk(p), 0.0) else ex)
        }
    }

    private fun options(slot: String, p: Profile, traits: Set<String>): List<String> {
        val l = usual(slot, p.gear, if (p.old) Level.NEW else p.level, traits); if (p.sore.isEmpty()) return l
        val no = avoid(p); return (l + data.yedek[slot]?.get(p.gear.key).orEmpty()).filter { it !in no }
    }
    private fun usual(slot: String, gear: Gear, lv: Level, traits: Set<String>): List<String> {
        for (t in listOf("agir", "uzunbacak", "uzunkol", "kisakol")) if (t in traits && !(lv == Level.NEW && slot == "kalca")) // yeni başlayana deadlift öne alınmaz
             data.beden[t]?.get(gear.key)?.get(slot)?.let { return it }
        val y = data.yuva.getValue(slot)
        return (if (lv == Level.NEW) y[gear.key + "_yeni"] else null) ?: y[gear.key].orEmpty()
    }

    private fun exercise(n: String, role: String, p: Profile, extra: Boolean, days: Int, kg: Double, best: Best?): Exercise {
        val sc = data.sema.getValue(p.goal.key).getValue(role); val lv = p.level.ordinal; val m = Library.find(n)
        val reps = when {
            m?.u == "sn" -> listOf(20, 30, 45)[lv]
            "barfiks" in n.lowercase() && m?.q == "Vücut ağırlığı" -> listOf(5, 6, 8)[lv]
            m?.q == "Vücut ağırlığı" -> listOf(8, 12, 15)[lv]
            else -> if (p.young || p.old) maxOf(sc.reps, 8) else sc.reps
        }
        // Rekor varsa ondan hesaplanan ağırlık, yoksa vücut ağırlığına göre bilerek hafif bir başlangıç.
        val rate = rate(n, p)
        val raw = when { rate == null -> 0.0; best != null && best.kg > 0 -> if (Library.assisted(n)) best.kg else minOf(best.kg * (1 + minOf(best.reps, 12) / 30.0) / (1 + (reps + 2) / 30.0), best.kg * 1.1); else -> rate * kg }
        return Exercise(n, sets(role, p, extra, days), reps, if (rate == null) 0.0 else round(raw, m?.q, m?.k))
    }

    /** Spor salonunda gerçekten takılabilen ağırlığa indirir. */
    fun round(kg: Double, gear: String?, muscle: String? = null): Double = when (gear) {
        "Dambıl" -> if (kg < 10) floor(kg).coerceAtLeast(2.0) else floor(kg / 2) * 2
        "Halter", "Smith" -> (floor(kg / 2.5) * 2.5).coerceAtLeast(if (muscle == "biceps") 10.0 else 20.0)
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
