package com.rustproof.app

import androidx.compose.ui.test.*
import org.junit.Assert.*
import org.junit.Test

class BuilderUiTest : UiBase() {
    private fun clean(f: (AppState) -> AppState = { it }) { rule.runOnUiThread { Store.update { f(AppState(last = Store.today, settings = Settings(theme = ThemeMode.LIGHT))) } }; settle() }

    @Test fun oneriyleIlkKurulum() {
        clean(); shot("b0-ilk"); tap("Bana göre öner"); shot("b1-sorular")
        tap("Orta"); tap("Boy"); rule.onNodeWithContentDescription("Boyun kaç santim?").performTextReplacement("180"); tap("Tamam")
        tap("İç bacak"); rule.onNodeWithContentDescription("İç bacağın kaç santim?").performTextReplacement("90"); tap("Tamam")
        rule.onNodeWithContentDescription("Boyun kaç santim?").assertDoesNotExist(); shot("b2-vucut")
        tap("Programı göster"); see("Bacakların uzun"); see("Hack squat"); shot("b3-onizleme")
        tap("Hack squat"); see("Hack squat"); desc("Geri"); see("Tüm vücut A")
        assertFalse(Store.state.onboarded)
    }

    @Test fun kisiselBilgiler() {
        clean(); tap("Bana göre öner"); tap("45 dk"); tap("Kadın"); tap("Yaş"); rule.onNodeWithContentDescription("Kaç yaşındasın?").performTextReplacement("55"); tap("Tamam")
        rule.onNodeWithContentDescription("Diz").performScrollTo(); desc("Diz"); shot("b1-agri")
        Store.state.settings.profile.let { assertEquals(55, it.age); assertEquals(Sex.FEMALE, it.sex); assertEquals(45, it.minutes); assertEquals(setOf(Sore.KNEE), it.sore) }
        tap("Programı göster"); see("Dizin için"); see("50 yaş"); shot("b3-kisisel")
    }

    @Test fun turSec() {
        clean { it.copy(onboarded = true, program = Plans.threeDay()) }
        tap("Program"); tap("Program oluştur"); tap("Türünü seç"); shot("b4-turler"); tap("Üst / alt"); shot("b5-tur")
        assertEquals(setOf(1, 2, 4, 5), Store.state.settings.profile.days)
        tap("Programı göster"); tap("Bu programı kullan"); see("Programın hazır."); assertEquals(setOf(1, 2, 4, 5), Store.state.program.keys); assertEquals("Üst vücut A", Store.state.program[1]!!.name)
        tap("Geri al"); assertEquals(3, Store.state.program.size)
    }

    @Test fun yazidanProgram() {
        clean { it.copy(onboarded = true, settings = it.settings.copy(theme = ThemeMode.DARK)) }
        tap("Program"); tap("Program oluştur"); tap("Elimde program var"); shot("b6-yaz")
        val f = rule.onNodeWithContentDescription("Programın")
        f.performTextReplacement("merhaba"); settle(); tap("Programı göster"); see("Hareket bulamadım")
        f.performTextReplacement("Göğüs\nBench press 4x8 60kg\nkelebekk 3x12\nSırt\nBarfiks 4x6\nuzaylı çekişi 3x10"); settle(); tap("Programı göster")
        see("2 gün, 4 hareket"); see("Kütüphanede bulamadım"); see("Yazdığın: kelebekk"); shot("b7-okunan")
        val odd = Nav.draft!!.notes.entries.first { it.value.isEmpty() }.key; val name = Nav.draft!!.program.values.flatMap { it.exercises }.first { it.id == odd }.name
        tap(name); see("Hangi hareket olduğunu seç."); rule.onNodeWithContentDescription("Kütüphanede ara").performTextInput("valiz"); settle(); shot("b7-esle"); tap("Valiz taşıma")
        assertEquals(name, Nav.draft!!.notes[odd]); assertEquals("Valiz taşıma", Nav.draft!!.program.values.flatMap { it.exercises }.first { it.id == odd }.name); gone("Kütüphanede bulamadım"); gone("kütüphanede yok")
        assertEquals("Valiz taşıma" to 1.0, Names.match(name)!!.let { Library.all[it.first].a to it.second })
        tap("Bu programı kullan"); assertEquals(listOf(1, 4), Store.state.program.keys.sorted()); assertEquals(60.0, Store.state.program[1]!!.exercises[0].kg, .0)
        tap("Program") // bugün antrenman günüyse uygulama Bugün ekranına geçer
        tap("Program oluştur"); tap("Elimde program var"); rule.onNodeWithContentDescription("Programın").performTextReplacement("Haftada 4 gün, evde dambılla kas yapmak istiyorum, 1.78 80 kilo"); settle(); tap("Programı göster")
        see("Anladığım: 4 gün"); see("Üst vücut A"); assertEquals(178, Store.state.settings.heightCm); assertEquals(80.0, Store.state.weights[Store.today]!!, .0); tap("Bölgesel"); see("Göğüs + Triceps")
    }

    @Test fun kendimKur() {
        Figure.frozen = .55f
        clean { it.copy(onboarded = true) }; tap("Program"); tap("Program oluştur"); tap("Kendim kurarım"); see("günleri seç"); tap("Pzt"); tap("Per"); shot("c0-gunler"); see("Pazartesi için hareket seç.")
        val ara = "${Library.all.size} hareket içinde ara"
        fun ekle(vararg n: String) = n.forEach { rule.onNodeWithContentDescription(ara).performTextReplacement(it); settle(); desc("$it ekle") }
        rule.onNodeWithText("Pazartesi").performClick(); settle(); ekle("Bench press", "Cable fly", "Şınav"); shot("c1-sec")
        desc("Şınav çıkar"); tap("Tamam, 2 hareket"); assertEquals("Göğüs", Store.state.own[1]!!.name); shot("c2-gun")
        tap("Bench press"); rule.onAllNodesWithContentDescription("3 set").onFirst().performClick(); settle(); rule.onNodeWithContentDescription("Bench press").performTextReplacement("5"); tap("Tamam")
        tap("Hareket ekle"); ekle("Barfiks"); rule.onNodeWithContentDescription(ara).performTextReplacement("Bench press"); settle(); desc("Bench press çıkar"); desc("Bench press ekle"); assertEquals(5, Store.state.own[1]!!.exercises.last().sets); desc("Geri"); desc("Geri")
        rule.onNodeWithText("Perşembe").performClick(); settle(); ekle("Squat"); tap("Tamam, 1 hareket"); desc("Geri"); shot("c3-ozet")
        assertTrue(Store.state.program.isEmpty()); tap("Programı göster"); shot("c4-onizleme"); tap("Bu programı kullan")
        assertEquals(setOf(1, 4), Store.state.program.keys); assertTrue(Store.state.own.isEmpty())
    }

    @Test fun oneriyiDegistir() {
        clean(); tap("Türünü seç"); tap("Tüm vücut"); tap("Programı göster"); rule.onNodeWithText("Hareketleri değiştir").performScrollTo(); tap("Hareketleri değiştir"); see("Kendim kurarım")
        assertEquals(setOf(1, 3, 5), Store.state.own.keys); rule.onNodeWithText("Pazartesi").performClick(); settle(); see("Tüm vücut A")
        val a = Store.state.own[1]!!; desc("Geri"); assertEquals(a, Store.state.own[1])
    }
}
@org.robolectric.annotation.Config(sdk = [31], qualifiers = "tr-rTR-w360dp-h640dp-xhdpi")
class BuilderSmallTest : UiBase() {
    @Test fun kucukEkran() {
        org.robolectric.RuntimeEnvironment.setFontScale(1.3f)
        rule.runOnUiThread { Store.update { AppState(last = Store.today, settings = Settings(theme = ThemeMode.LIGHT)) } }; settle()
        shot("b8-ilk"); tap("Bana göre öner"); shot("b8-sorular"); tap("Programı göster"); shot("b8-onizleme")
    }
}
class ScanTest {
    @Test fun oranlar() {
        // Ortalama bir vücut: gövde 288, uyluk 245, baldır 246, kol 332
        val p = mapOf(11 to (100f to 0f), 12 to (0f to 0f), 13 to (100f to 186f), 14 to (0f to 186f), 15 to (100f to 332f), 16 to (0f to 332f), 23 to (100f to 288f), 24 to (0f to 288f), 25 to (100f to 533f), 26 to (0f to 533f), 27 to (100f to 779f), 28 to (0f to 779f))
        assertEquals(Ratios(.85, 1.15), Scan.ratios(p)); assertNull(Scan.ratios(p - 23 - 24)); assertNull(Scan.ratios(p - 27 - 28)); assertEquals(Ratios(.85, 1.15), Scan.ratios(p - 11 - 13))
        assertNull(Scan.ratios(p + (25 to (100f to 330f)) + (26 to (0f to 330f))))
        assertNull(Scan.ratios(p + (15 to (190f to 80f)) + (16 to (-90f to 80f))))
        assertTrue(Builder.traits(null, null, Profile(photo = Ratios(.85, 1.15))).isEmpty())
    }
}
