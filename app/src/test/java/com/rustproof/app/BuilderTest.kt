package com.rustproof.app

import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import java.io.File

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [36], qualifiers = "tr-rTR")
class BuilderTest {
    private fun flat(r: PlanText.Result) = r.days.joinToString("\n") { d -> "${d.weekday ?: "-"} ${d.name}: " + d.ex.joinToString(", ") { "${it.name} ${it.sets}x${it.reps} ${num(it.kg)}" } }

    @Test fun pushGunuSinavDegil() { val r = PlanText.parse("1. Gün: Push\nIncline DB Press 3x8-12\n2. Gün: Pull\nT-bar row 4x8"); assertEquals(listOf("Push", "Pull"), r.days.map { it.name }); assertEquals(listOf(1, 1), r.days.map { it.ex.size }) }
    @Test fun herAyarGecerliProgramVerir() {
        var n = 0
        for (s in Builder.data.tur) for ((c, _) in s.gun) for (g in Gear.entries) if (g.key in s.yer) for (l in Level.entries) for (h in Goal.entries) for (body in listOf(null to null, 190 to 120.0)) {
            val p = Profile(l, h, g, Builder.spread(c).toSet(), spanCm = 200, legCm = 95)
            val w = Builder.build(s.id, p, body.first, body.second); n++
            assertEquals(c, w.size)
            for ((_, d) in w) {
                val names = d.exercises.map { it.name }
                assertTrue("${s.id} $c $g $l $names", names.size in 3..9); assertEquals(names.toString(), names.size, names.toSet().size)
                assertTrue(d.name.length <= 24)
                for (e in d.exercises) { val m = Library.find(e.name)!!; assertTrue(e.name, e.sets in 1..5 && e.reps in 3..45)
                    if (g == Gear.BODY) assertTrue(e.name, m.q == "Vücut ağırlığı" || m.k == "kardiyo"); if (g == Gear.DUMBBELL) assertTrue(e.name, m.q == "Dambıl" || m.q == "Vücut ağırlığı" || m.k == "kardiyo")
                    assertEquals(e.name, m.q == "Vücut ağırlığı" || m.k == "kardiyo", e.kg == 0.0) }
            }
        }
        assertTrue("$n", n > 200)
        for (g in Gear.entries) for (l in Level.entries) for (h in Goal.entries) for (c in 1..6) { val p = Profile(l, h, g, Builder.spread(c).toSet()); if (Builder.fits(p).isNotEmpty()) assertTrue(Builder.fits(p).any { it.id == Builder.recommend(p) }) }
    }

    @Test fun oneri() {
        fun r(days: Set<Int>, goal: Goal = Goal.MUSCLE, gear: Gear = Gear.GYM) = Builder.recommend(Profile(Level.MID, goal, gear, days))
        assertEquals("tum", r(setOf(1, 3, 5))); assertEquals("icb", r(setOf(1, 2, 3))); assertEquals("icb", r(setOf(6, 7, 1))); assertEquals("guc", r(setOf(1, 3, 5), Goal.STRENGTH)); assertEquals("tum", r(setOf(1, 3, 5), Goal.STRENGTH, Gear.DUMBBELL))
        assertEquals("ustalt", r(setOf(1, 2, 4, 5))); assertEquals("karma", r(setOf(1, 2, 3, 5, 6))); assertEquals("icb", r((1..6).toSet()))
        val p = Profile(Level.MID, spanCm = 192, legCm = 88)
        assertEquals(setOf("uzunkol", "uzunbacak"), Builder.traits(180, 80.0, p)); assertEquals(emptySet<String>(), Builder.traits(null, null, p)); assertEquals(setOf("agir"), Builder.traits(170, 95.0, Profile()))
        assertEquals(setOf("uzunbacak"), Builder.traits(180, 80.0, Profile(photo = Ratios(1.0, 1.18))))
        val a = Builder.build("tum", p, 180, 80.0)[1]!!.exercises.map { it.name }; assertEquals(listOf("Hack squat", "Dambıl bench press"), a.take(2))
        // Rekoru olan harekette ağırlık rekordan gelir, 20 kilonun altında halter olmaz.
        assertEquals(80.0, Builder.build("tum", Profile(), 180, 80.0, mapOf("Bench press" to Best(80.0, 10, 60.0, "2026-01-01")))[1]!!.exercises.first { it.name == "Bench press" }.kg, 0.01)
        // Boş bar bile ağır gelecek kişiye dambıl: 50 kilo, yeni başlayan.
        val hafif = Builder.build("tum", Profile(), 160, 50.0).values.flatMap { it.exercises }; assertTrue(hafif.none { it.name == "Bench press" }); assertEquals(6.0, hafif.first { it.name == "Dambıl bench press" }.kg, 0.01)
        // Rekor çok tekrarlıysa bile başlangıç rekorun üstüne en çok yüzde 10 çıkar.
        assertTrue(Builder.build("guc", Profile(Level.MID, Goal.STRENGTH), 180, 80.0, mapOf("Squat" to Best(60.0, 30, 60.0, "2026-01-01"))).values.flatMap { it.exercises }.first { it.name == "Squat" }.kg <= 66.0)
    }

    @Test fun kisiyeGoreProgram() {
        val yer = Sore.entries; val agri = listOf(emptySet(), setOf(yer[0]), setOf(yer[1]), setOf(yer[2]), yer.toSet())
        for (s in Builder.data.tur) for ((c, _) in s.gun) for (g in Gear.entries) if (g.key in s.yer) for (l in Level.entries) for (h in Goal.entries) for (a in agri) for ((yas, dk) in listOf(16 to 30, 40 to 45, 55 to 60, 70 to 30)) {
            val p = Profile(l, h, g, Builder.spread(c).toSet(), age = yas, sex = Sex.FEMALE, sore = a, minutes = dk); val no = a.flatMap { Builder.data.kacin.getValue(it.key) }
            for (d in Builder.build(s.id, p, 165, 60.0).values) {
                val e = d.exercises; val t = 5 + e.sumOf { if (Library.find(it.name)!!.k == "kardiyo") it.reps.toDouble() else it.sets * 2.25 + 1 }; val ad = "${s.id} $c $g $l $h $a $yas ${e.map { it.name to it.sets }}"
                assertTrue(ad, e.size in 3..9 && e.none { it.name in no } && e.map { it.name }.toSet().size == e.size); assertTrue("$t dk $ad", t <= dk + 2); assertTrue(ad, d.name.length <= 24)
                for (x in e) { val m = Library.find(x.name)!!; assertEquals(ad, m.q == "Vücut ağırlığı" || m.k == "kardiyo", x.kg == 0.0); if (g == Gear.BODY) assertTrue(ad, m.q == "Vücut ağırlığı" || m.k == "kardiyo"); if (g == Gear.DUMBBELL) assertTrue(ad, m.q == "Dambıl" || m.q == "Vücut ağırlığı" || m.k == "kardiyo")
                    if (yas != 40 && yas != 55 && x.kg > 0) assertTrue(ad, x.reps >= 8) }
            }
        }
        fun kg(p: Profile, n: String) = Builder.build("tum", p, 180, 80.0).values.flatMap { it.exercises }.first { it.name == n }.kg
        val o = Profile(Level.MID); assertTrue(kg(o.copy(sex = Sex.FEMALE), "Bench press") < kg(o, "Bench press")); assertTrue(kg(o.copy(age = 55), "Bench press") < kg(o, "Bench press")); assertEquals(kg(o, "Bench press"), kg(o.copy(age = 30, sex = Sex.MALE), "Bench press"), 0.0)
        val g = Profile(Level.MID, Goal.STRENGTH); assertEquals("guc", Builder.recommend(g)); for (q in listOf(g.copy(age = 16), g.copy(age = 70), g.copy(sore = setOf(Sore.BACK)))) assertEquals("tum", Builder.recommend(q))
        assertTrue(Builder.why("tum", o.copy(age = 16), 160, 80.0).none { "kitle" in it }); assertTrue(Builder.why("tum", o.copy(sore = setOf(Sore.KNEE), minutes = 30), 180, 80.0).let { w -> w.any { "Dizin" in it } && w.any { "30 dakika" in it } })
    }
    @Test fun gunSirasiVeZorluk() {
        fun guc(vararg d: Int) = Builder.build("guc", Profile(Level.MID, Goal.STRENGTH, Gear.GYM, d.toSet()), 180, 80.0).mapValues { it.value.name.substringBefore(' ') }
        assertEquals(mapOf(1 to "Squat", 3 to "Deadlift", 5 to "Bench"), guc(1, 3, 5)); assertEquals(mapOf(1 to "Bench", 2 to "Deadlift", 4 to "Squat"), guc(1, 2, 4)); assertEquals(mapOf(1 to "Squat", 4 to "Bench", 5 to "Deadlift"), guc(1, 4, 5))
        assertEquals(mapOf(1 to "Bench", 2 to "Deadlift", 7 to "Squat"), guc(1, 2, 7)); assertEquals(mapOf(2 to "Squat", 3 to "Bench", 4 to "Deadlift"), guc(2, 3, 4))
        // Ana hareketler önce gelir; aletsiz yeni başlayana pike şınav ve barfiks çıkmaz.
        for (s in Builder.data.tur) for ((c, _) in s.gun) for (g in Gear.entries) if (g.key in s.yer) for (d in Builder.build(s.id, Profile(Level.PRO, Goal.MUSCLE, g, Builder.spread(c).toSet()), 180, 80.0).values) { assertEquals("${s.id} $c $g ${d.exercises.map { it.name }}", d.exercises.filter { it.reps in listOf(8, 10, 12) && Library.find(it.name)!!.q != "Vücut ağırlığı" }.map { it.reps }.sorted(), d.exercises.filter { it.reps in listOf(8, 10, 12) && Library.find(it.name)!!.q != "Vücut ağırlığı" }.map { it.reps }) }
        for (id in listOf("tum", "ustalt")) for (kg in listOf(80.0, 120.0)) for (e in Builder.build(id, Profile(Level.NEW, Goal.FIT, Gear.BODY, if (id == "tum") setOf(1, 3, 5) else setOf(1, 2, 4, 5)), 180, kg).values.flatMap { it.exercises }) assertTrue(e.name, e.name != "Pike şınav" && "barfiks" !in e.name.lowercase() && "bandı" !in e.name && e.name != "Tempolu yürüyüş")
        // Ölçü hareketi değiştirmiyorsa değiştirdiği söylenmez.
        val p = Profile(Level.MID, spanCm = 192, legCm = 88); assertTrue(Builder.why("tum", p, 180, 80.0).any { "Kolların uzun" in it }); assertTrue(Builder.why("tum", Profile(Level.MID, spanCm = 170), 180, 80.0).none { "Kolların kısa" in it })
    }

    @Test fun yaziyiOkur() {
        val t = """
            HAFTALIK PROGRAM
            Pazartesi - Göğüs / Triceps
            1) Bench Press 4x8 60kg
            2) Incline DB Press: 3 x 10-12 (yavaş)
            - Kelebek 3 set 12 tekrar, 90 sn dinlenme
            * Triceps Push Down 4×12
            Salı: Dinlenme
            ÇARŞAMBA
            Sırt
            Lat Pulldwn 4*10 45 kg
            T Bar Row 4 set x 8
            Biceps
            Barbell curl 10x3
            Plank 3x40 sn
            Cuma: Squat 5x5 100kg, Leg Press 4x12, Romen deadlift 3x10
            Şeytan kürek çekişi 3x12
            Koşu bandı 20 dk
        """.trimIndent()
        assertEquals("""
            1 Göğüs / Triceps: Bench press 4x8 60, Eğimli dambıl press 3x10 10, Pec deck 3x12 20, Triceps pushdown 4x12 15
            3 Sırt: Lat pulldown 4x10 45, T-bar row 4x8 20, Barbell curl 3x10 20, Plank 3x40 0
            5 Ön bacak + Arka bacak: Squat 5x5 100, Leg press 4x12 20, Romanian deadlift 3x10 20, Şeytan kürek çekişi 3x12 0, Koşu bandı 1x20 0
        """.trimIndent(), flat(PlanText.parse(t)))
        val d = PlanText.draft(t)!!; assertEquals(setOf(1, 3, 5), d.program.keys); assertTrue(d.why.toString(), d.why[0] == "3 gün, 13 hareket okundu." && d.why[1].startsWith("1 hareket"))
    }

    @Test fun ingilizceVeBaslikcaZayifMetin() {
        assertEquals("""
            - Push: Bench press 5x5 20, Omuz press 3x8 20, Yana açış 3x15 10, Dips 3x10 0
            - Pull: Deadlift 3x5 20, Orta tutuş barfiks 4x8 0, Cable row 3x10 15, Face pull 3x15 15, Hammer curl 3x12 10
            - Legs: Squat 4x6 20, Leg press 3x12 20, Leg curl 3x12 20, Calf raise 4x15 20
        """.trimIndent(), flat(PlanText.parse("Push Day\nBench Press 5x5\nOverhead press 3 sets of 8\nLateral raises 3x15\nDips\nPull\nDeadlift 3x5\nPull ups 4x8\nSeated row 3x10\nFace pulls 3x15\nHammer curls 3x12\nLegs\nBack squat 4x6\nLeg press 3 12\nHamstring curl 3x12\nStanding calf raise 4x15").let { r -> PlanText.Result(r.days.map { PlanText.Day(it.name.removeSuffix(" Day"), it.weekday, it.ex) }, r.notes, r.skipped) }))
        assertEquals("- Göğüs + Omuz: Bench press 4x8 20, Omuz press 3x10 20", flat(PlanText.parse("bench 4x8 ohp 3x10")))
        assertEquals("1. gün ve 2. gün", 2, PlanText.parse("1. Gün\nsquat 3x5\n2. Gün\nbench 3x5").days.size)
        assertTrue(PlanText.parse("bugün hava çok güzel\nmarkete gittim").days.isEmpty()); assertNull(PlanText.draft("4 gün üst alt istiyorum"))
    }

    @Test fun eslesme() {
        fun m(s: String) = PlanText.match(s)?.takeIf { it.second >= PlanText.SURE }?.let { Library.all[it.first].a }
        for ((q, a) in listOf("incline bench" to "Eğimli bench press", "decline bench press" to "Ters eğimli bench press", "bench pres" to "Bench press", "lat pull down" to "Lat pulldown", "RDL" to "Romanian deadlift", "bulgarian split squats" to "Bulgar split squat",
            "leg extention" to "Leg extension", "dumbbell shoulder press" to "Dambıl omuz press", "squad" to "Squat", "yan açış" to "Yana açış", "şınav" to "Şınav", "dumbell curl" to "Dambıl curl", "seated leg curl" to "Oturarak leg curl", "Romanian Deadlfit" to "Romanian deadlift", "cable crossover" to "Cable fly"))
            assertEquals(q, a, m(q))
        for (m in Library.all) { assertEquals(m.a, PlanText.match(m.a)!!.first.let { Library.all[it].a }); assertEquals(m.e, m.a, PlanText.match(m.e)!!.first.let { Library.all[it].a }) }
        assertNull(m("sihirli kanat hareketi"))
    }

    /** Web'deki tools/program/dene.js ile aynı liste: iki dilde, uygulamaların ve salonların kullandığı adlar. */
    @Test fun adListesi() {
        val bad = ArrayList<String>(); val out = StringBuilder()
        for (l in File("../tools/program/isimler.txt").readLines()) {
            if (l.isBlank() || l[0] == '#') continue
            val (q, a) = l.split(" = "); val r = PlanText.parse("Pazartesi\n$q 3x10"); val e = r.days.firstOrNull()?.ex?.firstOrNull(); val got = if (e == null || r.notes[e.id] == "") "-" else e.name
            if (got != a) bad += "$q = $a -> $got"
            out.append(q + "|" + Names.close(q, 5).joinToString(",") + "|" + "%.3f".format(java.util.Locale.ROOT, Names.match(q)?.second ?: 0.0) + "\n")
        }
        File("build/adlar.txt").writeText(out.toString()) // web sonucuyla karşılaştırmak için
        assertEquals(emptyList<String>(), bad)
    }

    /** Setin, kilonun, sürenin yazılış biçimleri. Web'deki tools/program/dene.js ile aynı liste. */
    @Test fun yaziBicimleri() {
        val bad = File("../tools/program/yazilar.txt").readLines().filter { it.isNotBlank() && it[0] != '#' }.mapNotNull { l ->
            val (q, want) = l.split(" => "); val r = PlanText.parse(q.replace("\\n", "\n"))
            val got = r.days.joinToString(" / ") { d -> "${d.weekday ?: "-"} ${d.name}: " + d.ex.joinToString(", ") { (if (r.notes[it.id] == "") "?" else "") + "${it.name} ${it.sets}x${it.reps} ${num(it.kg).replace(',', '.')}" } }.ifEmpty { "-" } + if (r.skipped.isEmpty()) "" else " # " + r.skipped.joinToString("; ")
            if (got == want) null else "$q\n  beklenen $want\n  çıkan    $got"
        }
        assertEquals("", bad.joinToString("\n"))
        assertTrue(PlanText.draft("Pazartesi\nBench press 4x8\nPazartesi\nSquat 5x5")!!.let { d -> d.program.size == 2 && d.why.any { "iki kez" in it } })
    }

    @Test fun istekCumlesi() {
        val p0 = Profile(Level.NEW, Goal.MUSCLE, Gear.GYM, setOf(1, 3, 5))
        fun w(s: String) = PlanText.wish(s, p0)!!
        assertNull(w("3 gün evde 2x10 kg dambıl ile kas yapmak istiyorum").kg); assertNull(w("bench 100 kg basıyorum güç istiyorum 4 gün").kg); assertEquals(92.0, w("kilom 92 kg, 3 gün zayıflamak istiyorum").kg!!, .0); assertEquals(85.0, w("3 gün kas 85 kg").kg!!, .0)
        assertEquals(Goal.MUSCLE, w("performans için 3 gün").profile.goal)
        assertEquals("Aletsiz program haftada 2, 3 ya da 4 gün olur. Gün sayısını değiştir.", w("haftada 6 gün aletsiz").let { Builder.refuse(it.split, it.profile) }); assertNotNull(w("arnold aletsiz 3 gün").let { Builder.refuse(it.split, it.profile) }); assertNull(w("4 gün üst alt").let { Builder.refuse(it.split, it.profile) })
        val w = PlanText.wish("Haftada 4 gün üst alt istiyorum, evde dambılım var, yeni başlıyorum, 1.82 boyundayım 90 kiloyum, yağ yakmak istiyorum", Profile())!!
        assertEquals("ustalt", w.split); assertEquals(Profile(Level.NEW, Goal.FIT, Gear.DUMBBELL, setOf(1, 2, 4, 5)), w.profile); assertEquals(182, w.cm); assertEquals(90.0, w.kg!!, .0)
        assertEquals(setOf(2, 4, 6), PlanText.wish("salı perşembe cumartesi salona gidiyorum", Profile())!!.profile.days)
        assertEquals(6, PlanText.wish("arnold 6 gün", Profile())!!.profile.days.size); assertNull(PlanText.wish("merhaba", Profile()))
    }

    @Test fun tabloFotografi() {
        fun p(s: String, x: Int, y: Int, w: Int = s.length * 10) = Piece(s, x, y, x + w, y + 20)
        // Satırlar sütunlara bölünmüş tek gün
        assertEquals("- Göğüs: Bench press 4x8 60, Pec deck 3x12 30", flat(PlanText.parse(Layout.text(listOf(p("Göğüs", 0, 0), p("Bench Press", 0, 40), p("4", 200, 42), p("8", 250, 41), p("60", 300, 40), p("30", 300, 81), p("Pec Deck", 0, 80), p("3x12", 200, 80))))))
        // Günler yan yana
        assertEquals("1 Tüm vücut: Squat 5x5 20\n3 Göğüs: Bench press 4x8 20\n5 Kalça: Deadlift 3x5 20".replace("Tüm vücut", "Ön bacak"), flat(PlanText.parse(Layout.text(listOf(p("Pazartesi", 0, 0), p("Çarşamba", 200, 2), p("Cuma", 400, 1), p("Squat 5x5", 0, 40), p("Bench 4x8", 200, 40), p("Deadlift 3x5", 400, 40))))))
    }
}
