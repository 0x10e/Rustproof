package com.rustproof.app

import androidx.compose.ui.test.*
import org.junit.After
import org.junit.Assert.*
import org.junit.Test

class LibraryTest : UiBase() {
    @After fun coz() { Figure.frozen = null }

    @Test fun veriTam() {
        val all = Library.all
        assertTrue("${all.size}", all.size >= 679); assertEquals(all.size, all.map { it.a.lowercase() }.toSet().size)
        for ((i, m) in all.withIndex()) {
            assertTrue(m.a, m.s.size >= 2 && m.d.isNotBlank() && m.k in Library.muscles && m.y.all { it in Library.muscles } && m.u in setOf("tekrar", "sn", "dk"))
            val h = Body.motion(i); assertTrue(m.a, h.ends.isNotEmpty() && h.kind in 0..3 && (h.kind != 1 || h.ms > 0) && h.yaw == Body.head(i).yaw && h.parts.all { it.type in 0..2 && (it.type != 1 || it.a in Body.shapes.indices) && it.stuff in 0..6 })
            for (t in 0L..12_000L step 37) assertTrue(m.a, phase(h.kind, h.ms, t) in 0f..1f)
            val c = cycle(h.kind, h.ms); for (t in listOf(0L, 400L, 1900L)) assertEquals(m.a, phase(h.kind, h.ms, t), phase(h.kind, h.ms, t + c), 1e-4f)
            if (m.k !in setOf("tum", "kardiyo", "esneme")) assertTrue(m.a, h.main[0] or h.main[1] != 0)
            for (q in listOf("a", "k", "ca", "ck")) App.ctx.assets.open("kucuk/$q$i.webp").close()
            if (m.c != null) App.ctx.assets.open("cizim/${m.c}.webp").close()
        }
        fun main(name: String) = Body.motion(Library.indexOf(name)).main.map { it != 0 } // sol, sağ
        assertEquals(listOf(true, true), main("Bench press")); assertEquals(listOf(true, false), main("Tek kol dambıl row")); assertEquals(listOf(false, true), main("Midye"))
        for (p in listOf(Plans.threeDay(), Plans.fourDay())) for (e in p.values.flatMap { it.exercises }) assertTrue(e.name, Library.indexOf(e.name) >= 0)
        assertEquals(Library.indexOf("Dambıl bench press"), Library.search("dambil BENCH", null, null).first { Library.all[it].a == "Dambıl bench press" })
        assertTrue(Library.search("zzz", null, null).isEmpty())
        assertEquals("40 sn", load(0.0, 40, "Plank")); assertEquals("60 kg × 8", load(60.0, 8, "Squat"))
    }

    /** Web ve Android aynı gölgelendiriciyi kullanır; biri değişirse öbürü de değişmeli. */
    @Test fun webleAyniCizer() {
        assertEquals(Library.all.size, Body.count)
        val js = java.io.File("../web/uc.js").readText().replace("\r", "")
        for ((name, kt) in listOf("VS_GOVDE" to Shaders.BODY_VS, "VS_PARCA" to Shaders.PART_VS, "FS" to Shaders.LIT_FS, "FS_DERIN" to Shaders.DEPTH_FS, "VS_YER" to Shaders.FLOOR_VS, "FS_YER" to Shaders.FLOOR_FS)) {
            val own = js.substringAfter("const $name=").substringBefore("`;").replace("VS_ORTAK+`", "").removePrefix("`").replace("\${KEMIK}", "27")
            assertEquals(name, own.trim(), kt.replace("\r", "").removePrefix(if (name in setOf("VS_GOVDE", "VS_PARCA")) Shaders.COMMON.replace("\r", "") else "").trim())
        }
    }

    @Test fun eskiKayitTasinir() {
        val s = AppState(program = mapOf(1 to Workout("A", PlateColor.RED, listOf(Exercise("Eğimli dumbbell press", 3, 8, 20.0), Exercise("Plank", 3, 1, 0.0)))), best = mapOf("Eğimli dumbbell press" to Best(20.0, 8, 20.0, "2026-12-01"))).upgrade()
        assertEquals(listOf("Eğimli dambıl press" to 8, "Plank" to 40), s.program[1]!!.exercises.map { it.name to it.reps }); assertNotNull(s.best["Eğimli dambıl press"]); assertSame(s.best, s.best)
    }

    @Test fun vucutKitleIndeksi() {
        val b = Bmi(76.9, 180); assertEquals(23.7, b.value, 0.0); assertEquals("Normal", b.label); assertTrue(b.low in 59.9..60.0 && b.high in 80.6..80.7)
        assertEquals("Zayıf", Bmi(55.0, 180).label); assertEquals("Fazla kilolu", Bmi(81.0, 180).label); assertEquals("Obez", Bmi(100.0, 180).label)
    }

    private fun gez(theme: ThemeMode, on: String) {
        Figure.frozen = .55f
        sample(theme); shot("$on-0-bugun"); tap("Hareketler"); shot("$on-1-liste")
        rule.onNodeWithContentDescription("${Library.all.size} hareket içinde ara").performTextInput("makas"); settle(); tap("Makas"); shot("$on-2-makas")
        see("Nasıl yapılır"); tap("Programa ekle"); shot("$on-3-gun"); tap("Pazartesi"); see("Pazartesi gününe eklendi.")
        assertEquals("Makas", Store.state.program[1]!!.exercises.last().name)
        desc("Geri"); see("Makas") // arama yerinde duruyor
        rule.onNodeWithContentDescription("${Library.all.size} hareket içinde ara").performTextReplacement(""); settle()
        tap("Bütün kaslar"); shot("$on-4-kas"); tap("Ön bacak"); tap("Squat"); shot("$on-5-squat"); see("Parmağını üstünde kaydırarak da çevirebilirsin."); tap("Arkadan"); desc("Durdur"); see("Yavaş"); rule.onNodeWithText("Everkinetic, CC BY-SA 4.0").assertDoesNotExist()
        tap("2B çizim"); assertEquals(FigureMode.DRAWING, Store.state.settings.figure); shot("$on-5-squat-2b")
        rule.onNodeWithText("Everkinetic, CC BY-SA 4.0").performScrollTo(); shot("$on-6-cizim"); desc("Geri")
        tap("Gelişim"); rule.onNodeWithText("Vücut kitle indeksi").performScrollTo(); tap("Vücut kitle indeksi")
        rule.onNodeWithContentDescription("Boyun kaç santim?").performTextReplacement("180"); tap("Tamam"); assertEquals(180, Store.state.settings.heightCm)
        rule.onNodeWithText("Boy").performScrollTo(); shot("$on-7-indeks")
    }
    @Test fun gezAcik() = gez(ThemeMode.LIGHT, "l1")
    @Test fun gezKoyu() = gez(ThemeMode.DARK, "l2")

    @Test fun gunEkle() {
        Figure.frozen = .55f
        rule.runOnUiThread { Store.update { it.copy(onboarded = true, program = Plans.fourDay()) } }; settle()
        tap("Program"); tap("Pazartesi"); rule.onNodeWithText("Hareket ekle").performScrollTo(); tap("Hareket ekle"); shot("l3-sec")
        rule.onNodeWithContentDescription("${Library.all.size} hareket içinde ara").performTextInput("valiz"); settle(); desc("Valiz taşıma ekle"); shot("l3-secili"); tap("Tamam, 6 hareket")
        val e = Store.state.program[1]!!.exercises.last(); assertEquals("Valiz taşıma" to 30, e.name to e.reps)
        shot("l3-eklendi"); tap("Nasıl yapılır"); see("Suitcase Carry"); desc("Geri"); see("Pazartesi")
    }
    @Test fun gecis() {
        Figure.frozen = .55f; sample(ThemeMode.LIGHT); rule.mainClock.autoAdvance = false
        rule.onAllNodesWithText("Hareketler").filterToOne(hasClickAction()).performClick(); rule.mainClock.advanceTimeBy(100); com.github.takahirom.roborazzi.captureScreenRoboImage("../.shots/l4-gecis.png")
        rule.mainClock.autoAdvance = true; settle()
    }
}
@org.robolectric.annotation.Config(sdk = [31], qualifiers = "w360dp-h640dp-xhdpi")
class LibrarySmallTest : UiBase() {
    @Test fun kucuk() {
        Figure.frozen = .55f; org.robolectric.RuntimeEnvironment.setFontScale(1.3f); sample(ThemeMode.DARK); tap("Hareketler"); shot("k5-liste"); tap("Bench press"); shot("k6-bench"); Figure.frozen = null
    }
}
