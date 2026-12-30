package com.rustproof.app

import androidx.compose.ui.semantics.SemanticsNode
import androidx.compose.ui.semantics.SemanticsProperties
import androidx.compose.ui.semantics.getOrNull
import androidx.compose.ui.test.onRoot
import org.junit.Assert.*
import org.junit.Test
import org.robolectric.annotation.Config
import java.io.File

/** İngilizce: sözlük eksiksiz mi, kayıt Türkçe mi kalıyor, ekranlar İngilizce mi. */
class LangTest : UiBase() {
    private val harf = Regex("[çğıöşüÇĞİÖŞÜ]")
    private fun dil(l: Language) { rule.runOnUiThread { Store.update { it.copy(settings = it.settings.copy(lang = l)) } }; settle() }

    @Test fun herYazininKarsiligiVar() {
        val yok = ArrayList<String>(); var n = 0
        for (f in File("src/main/java/com/rustproof/app").listFiles()!!) for (m in Regex("\\btx\\(\"((?:[^\"\\\\]|\\\\.)*)\"").findAll(f.readText())) {
            n++; val k = m.groupValues[1].replace("\\\"", "\"").replace("\\n", "\n"); if (!Lang.has(k.trim())) yok += "${f.name}: $k"
        }
        assertTrue("$n yazı", n > 300); assertEquals(emptyList<String>(), yok)
        dil(Language.EN)
        val ad = Tab.entries.map { it.label } + SoundPack.entries.map { it.label } + Level.entries.map { it.label } + Goal.entries.map { it.label } + Gear.entries.map { it.label } + PlateColor.entries.map { it.ink.label } +
            Library.muscles.values + Library.gear.map { tx(it) } + DAYS_SHORT.toList() + Builder.data.tur.flatMap { t -> t.gun.values.flatten() }.map { Lang.day(it.ad) }
        assertEquals(emptyList<String>(), ad.filter { harf.containsMatchIn(it) })
    }

    @Test fun hareketlerinIngilizcesiTam() {
        for (m in Library.all) {
            assertEquals(m.a, m.s.size, m.se.size); assertTrue(m.a, m.de.isNotBlank() && m.e.isNotBlank())
            for (t in m.se + m.de + m.e) assertFalse("${m.a}: $t", harf.containsMatchIn(t))
        }
        dil(Language.EN); val m = Library.find("Bench press")!!; assertEquals(m.se, m.steps); assertEquals(m.de, m.care)
        assertTrue(Library.search("chest", null, null).isNotEmpty()); assertTrue(Library.search("göğüs", null, null).isEmpty() || Library.search("lat pulldown", null, null).isNotEmpty())
        dil(Language.TR); assertEquals(m.s, m.steps); assertTrue(Library.search("göğüs", null, null).isNotEmpty())
    }

    @Test fun kayitTurkceKalir() {
        sample(ThemeMode.LIGHT); val once = Store.state; dil(Language.EN)
        assertEquals(once.program, Store.state.program); assertEquals(once.history, Store.state.history)
        assertEquals("Chest + Triceps", Lang.day("Göğüs + Triceps")); assertEquals("elle yazılan ad kalır", "Benim günüm", Lang.day("Benim günüm"))
        assertEquals("1 set", tx("{0} set", 1)); assertEquals("3 sets", tx("{0} set", 3))
    }

    @Test fun eskiKayitTurkceAcilir() {
        val f = File(App.ctx.filesDir, "state.json")
        rule.runOnUiThread { Store.update { it.copy(settings = it.settings.copy(lang = Language.EN)) } }
        val yeni = f.readText(); assertTrue(yeni, "\"lang\":\"EN\"" in yeni)
        try {
            f.writeText(yeni.replace("\"lang\":\"EN\",", "").replace(",\"lang\":\"EN\"", "")); rule.runOnUiThread { Store.init(App.ctx) }
            assertEquals(Language.TR, Store.state.settings.lang)
            f.writeText(yeni); rule.runOnUiThread { Store.init(App.ctx) }; assertEquals(Language.EN, Store.state.settings.lang)
        } finally { rule.runOnUiThread { Store.update { it.copy(settings = it.settings.copy(lang = Language.SYSTEM)) } } }
    }

    @Test fun surumNotuDileGore() {
        val not = "- **Bir**\n- İki\n\n**Kurulum:** x\n\n**English**\n\n- One\n- Two"
        dil(Language.TR); assertEquals(listOf("- **Bir**", "- İki"), Update.news(not)); assertEquals(listOf("- a"), Update.news("- a"))
        dil(Language.EN); assertEquals(listOf("- One", "- Two"), Update.news(not)); assertEquals("eski notlarda İngilizce yok", listOf("- a"), Update.news("- a"))
    }

    @Test fun ingilizceProgramOkunur() {
        dil(Language.EN)
        val d = PlanText.draft("Monday: Push\nBench Press 4x8 135 lb\nLateral raise 3x15\nThursday: Legs\nBack squat 5x5")!!
        assertEquals(setOf(1, 4), d.program.keys); assertEquals("Bench press", d.program.getValue(1).exercises[0].name)
        assertEquals(emptyList<String>(), d.why.filter { harf.containsMatchIn(it) })
    }

    @Test fun ayardanDegisir() {
        sample(ThemeMode.LIGHT); see("Göğüs"); desc("Ayarlar"); tap("English"); see("Settings"); gone("Ayarlar"); shot("en-ayar")
        tap("Türkçe"); see("Ayarlar")
    }
}

/** Telefon Türkçe değilse uygulama ilk açılışta İngilizce gelir. */
@Config(sdk = [36], qualifiers = "en-rUS-w411dp-h891dp-xhdpi")
class EnglishScreensTest : UiBase() {
    private val harf = Regex("[çğışÇĞİŞ]")
    private fun bak(ad: String) {
        shot(ad); val l = ArrayList<String>()
        fun gez(n: SemanticsNode) {
            n.config.getOrNull(SemanticsProperties.Text)?.forEach { l += it.text }
            n.config.getOrNull(SemanticsProperties.ContentDescription)?.let { l += it }; n.children.forEach(::gez)
        }
        gez(rule.onRoot(useUnmergedTree = true).fetchSemanticsNode()); assertEquals(ad, emptyList<String>(), l.filter { harf.containsMatchIn(it) && it != "Türkçe" })
    }
    @Test fun ekranlar() {
        assertTrue(Lang.en); bak("en0-ilk"); sample(ThemeMode.LIGHT); bak("en1-bugun")
        tap("Program"); bak("en2-program"); tap("Exercises"); bak("en3-hareketler"); tap("Progress"); bak("en4-gelisim"); tap("Gains"); bak("en4-guc"); tap("1 month"); bak("en4-guc-ay"); tap("History"); bak("en5-gecmis")
        desc("Settings"); bak("en6-ayar"); rule.runOnUiThread { Nav.open(Page.Reminders) }; settle(); bak("en7-hatirlatma")
        rule.runOnUiThread { Nav.stack.clear(); Nav.open(Page.Info(Library.indexOf("Bench press"))) }; settle(); bak("en8-inceleme")
        rule.runOnUiThread { Nav.stack.clear(); Nav.open(Page.Types) }; settle(); bak("en9-turler")
        rule.runOnUiThread { Nav.stack.clear(); Nav.tab = Tab.TODAY }; settle(); tap("Continue"); bak("en10-antrenman")
    }
}
