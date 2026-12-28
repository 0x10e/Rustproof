package com.rustproof.app

import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import java.io.File

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [36])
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
        assertEquals(20.0, Builder.build("tum", Profile(), 160, 50.0)[1]!!.exercises.first { it.name == "Bench press" }.kg, 0.01)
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

    @Test fun istekCumlesi() {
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
