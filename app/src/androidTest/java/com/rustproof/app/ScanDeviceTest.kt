package com.rustproof.app

import android.content.pm.PackageManager
import android.graphics.BitmapFactory
import android.util.Log
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import kotlinx.coroutines.runBlocking
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

/** Yazı ve duruş tanımanın gerçek Android üstünde çalıştığını dener. */
@RunWith(AndroidJUnit4::class)
class ScanDeviceTest {
    private val inst = InstrumentationRegistry.getInstrumentation()
    private fun img(n: String) = inst.context.assets.open(n).use { BitmapFactory.decodeStream(it)!! }
    private fun read(n: String) = runBlocking { Scan.text(img(n)) }.also { Log.i("SCAN", "$n\n$it") }.let { PlanText.parse(it) }
        .days.joinToString("\n") { d -> "${d.weekday} ${d.name}: " + d.ex.joinToString(", ") { "${it.name} ${it.sets}x${it.reps}" } }.also { Log.i("SCAN", it) }

    @Test fun liste() = assertEquals("""
        1 Göğüs / Triceps: Bench press 4x8, Eğimli dambıl press 3x10, Pec deck 3x12, Triceps pushdown 4x12
        3 Sırt: Lat pulldown 4x10, Barbell row 4x8, Barbell curl 3x12
        5 Bacak: Squat 5x5, Leg press 4x12, Şınav 3x15
    """.trimIndent(), read("liste.png"))

    @Test fun tablo() { val s = read("tablo.png").lines().map { it.substringAfter(": ") }
        assertEquals(listOf("Squat 5x5, Leg curl 3x12, Calf raise 4x15", "Bench press 4x8, Dips 3x10, Yana açış 3x15", "Deadlift 3x5, Barfiks 4x6, Hammer curl 3x12"), s) }

    @Test fun vucut() {
        // Fotoğraflar depoda yok: boydan dört kişi fotoğrafını v1.jpg ile v4.jpg adıyla androidTest/assets içine koy.
        org.junit.Assume.assumeTrue("v1.jpg" in inst.context.assets.list("").orEmpty())
        val r = (1..4).map { i -> runBlocking { Scan.body(img("v$i.jpg")) }.also { Log.i("SCAN", "v$i $it") } }
        assertNotNull(r.firstOrNull { it != null }); assertNull(runBlocking { Scan.body(img("liste.png")) })
    }

    /** İnternet yalnızca sürüm denetimi için var: tanıma kütüphanesinin istatistik göndereceği servis çıkarılmış olmalı. */
    @Test fun tanimaVeriGonderemez() {
        val pm = inst.targetContext.packageManager; val p = pm.getPackageInfo("com.rustproof.app", PackageManager.GET_SERVICES or PackageManager.GET_PERMISSIONS)
        assertTrue(p.services.orEmpty().none { "TransportBackendDiscovery" in it.name }); assertFalse("android.permission.ACCESS_NETWORK_STATE" in p.requestedPermissions!!)
    }
}
