package com.rustproof.app

import androidx.compose.ui.test.*
import org.junit.Assert.*
import org.junit.Test

class ScreensLightTest : UiBase() {
    @Test fun hepsi() {
        shot("s0-ilk"); sample(ThemeMode.LIGHT)
        tap("Program"); shot("s1-program"); tap("Gelişim"); shot("s2-kilo")
        tap("Kilo ekle"); shot("s3-kilo-ekle"); rule.onNodeWithContentDescription("Bugün kaç kilosun?").performTextReplacement("77,4"); tap("Tamam")
        assertEquals(77.4, Store.state.weights[Store.today]!!, 0.0)
        tap("Kaldırdığım"); shot("s4-kaldir"); tap("Güç ve kas"); shot("s4-guc"); tap("1 ay"); shot("s4-guc-ay")
        tap("Leg press"); see("Rekorların"); tap("Geçmiş"); shot("s5-gecmis")
    }
}
class ScreensDarkTest : UiBase() {
    @Test fun hepsi() {
        sample(ThemeMode.DARK); shot("d1-bugun"); tap("Devam et"); tap("Seti tamamla"); shot("d2-antrenman"); desc("Antrenmandan çık")
        tap("Gelişim"); tap("Kaldırdığım"); shot("d3-kaldir"); tap("Güç ve kas"); shot("d3-guc"); tap("Geçmiş"); shot("d4-gecmis")
        desc("Ayarlar"); shot("d5-ayarlar"); tap("Hatırlatma ayarları"); shot("d6-hatirlatma")
        tap("Hatırlatma ekle"); rule.onNodeWithContentDescription("Ne hatırlatayım? Örneğin su iç").performTextInput("Su iç"); settle(); shot("d7-ekle"); tap("Kaydet")
        assertEquals("Su iç", Store.state.custom.single().title); see("Su iç");
    }
}
class ProgramUiTest : UiBase() {
    @Test fun duzenle() {
        rule.runOnUiThread { Store.update { it.copy(onboarded = true, program = Plans.fourDay()) } }; settle()
        tap("Program"); tap("Pazartesi"); tap("Bench press"); shot("p1-duzenle")
        tap("Hareket ekle"); rule.onNodeWithContentDescription("${Library.all.size} hareket içinde ara").performTextInput("Zercher yürüyüş"); settle(); shot("p2-ara"); tap("\"Zercher yürüyüş\" ekle"); tap("Tamam, 6 hareket")
        assertEquals("Zercher yürüyüş", Store.state.program[1]!!.exercises.last().name)
        desc("Geri"); tap("Çarşamba"); see("İlk hareketi ekle"); desc("Geri"); assertNull("boş bırakılan gün kalmaz", Store.state.program[3])
        tap("Salı"); desc("Bu günü dinlenme yap"); assertNull(Store.state.program[2]); tap("Geri al"); assertNotNull(Store.state.program[2])
        val a = Store.export(); rule.runOnUiThread { assertFalse(Store.import("bozuk")); assertFalse(Store.import("{}")); assertTrue(Store.import(a)); Store.loadSample(); Store.leaveSample() }; assertEquals(4, Store.state.program.size)
    }
}
@org.robolectric.annotation.Config(sdk = [31], qualifiers = "tr-rTR-w360dp-h640dp-xhdpi")
class SmallPhoneTest : UiBase() {
    @Test fun kucukEkranBuyukYazi() {
        org.robolectric.RuntimeEnvironment.setFontScale(1.3f)
        sample(ThemeMode.LIGHT); shot("k1-bugun"); tap("Devam et"); tap("Seti tamamla"); shot("k2-antrenman"); desc("Antrenmandan çık")
        tap("Gelişim"); shot("k3-kilo"); tap("Güç ve kas"); shot("k3-guc"); desc("Ayarlar"); tap("Hatırlatma ayarları"); shot("k4-hatirlatma")
    }
}
