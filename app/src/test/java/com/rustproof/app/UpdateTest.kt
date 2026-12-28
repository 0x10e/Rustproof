package com.rustproof.app

import org.junit.Assert.*
import org.junit.Test
import java.io.File

class UpdateTest : UiBase() {
    private fun yanit(tag: String, url: String = "https://github.com/${Update.REPO}/releases/download/$tag/Rustproof.apk", digest: String? = "\"sha256:ab\"", ek: String = "") =
        """{"tag_name":"$tag","body":"x\n- **Yeni** hareketler\n- Düzeltmeler","draft":false,"prerelease":false,$ek"assets":[{"name":"notlar.txt","browser_download_url":"https://x"},{"name":"Rustproof.apk","size":5,"digest":$digest,"browser_download_url":"$url"}],"bilinmeyen":1}"""

    @Test fun surumSirasi() {
        assertTrue(Update.newer("v1.10", "1.9")); assertTrue(Update.newer("2", "1.9.9")); assertTrue(Update.newer("1.1.1", "1.1"))
        assertFalse(Update.newer("1.1", "1.1.0")); assertFalse(Update.newer("v1.0", "1.1")); assertFalse(Update.newer("bozuk", "1.1"))
    }
    @Test fun yanitOkunur() {
        val r = Update.parse(yanit("v9.2"), "1.1")!!; assertEquals("9.2", r.version); assertEquals("Rustproof.apk", r.apk!!.name)
        assertNull(Update.parse(yanit("v1.1"), "1.1")); assertNull(Update.parse("{}", "1.1")); assertNull(Update.parse("<html>", "1.1"))
        assertNull("özetsiz", Update.parse(yanit("v9", digest = null), "1.1")); assertNull("başka depo", Update.parse(yanit("v9", url = "https://github.com/baskasi/Rustproof/releases/download/v9/Rustproof.apk"), "1.1"))
        assertNull("taslak", Update.parse(yanit("v9").replace("\"draft\":false", "\"draft\":true"), "1.1"))
    }
    @Test fun yabanciDosyaKurulmaz() {
        val f = File(App.ctx.cacheDir, "sahte.apk").apply { writeText("apk değil") }
        assertEquals("Dosyanın imzası tutmuyor, kurulmadı.", runCatching { Update.verify(f) }.exceptionOrNull()?.message); assertFalse(f.exists())
        val g = File(App.ctx.cacheDir, "a").apply { writeText("abc") }; assertEquals("ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad", Update.sha(g))
    }
    @Test fun ayarlarda() {
        sample(ThemeMode.LIGHT); desc("Ayarlar"); see("Sürüm ${App.ctx.packageManager.getPackageInfo(App.ctx.packageName, 0).versionName}"); shot("u1-ayar"); assertTrue(Store.state.settings.updates)
    }
}
