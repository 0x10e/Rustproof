package com.rustproof.app

import android.content.Intent
import android.graphics.Bitmap
import android.os.SystemClock
import android.view.accessibility.AccessibilityNodeInfo
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

/** Set sayısı yazılmamış eski bir yedekle Güç ve kas ekranını gerçek Android'de açar. */
@RunWith(AndroidJUnit4::class)
class GainsDeviceTest {
    private val inst = InstrumentationRegistry.getInstrumentation()
    private val out = InstrumentationRegistry.getArguments().getString("additionalTestOutputDir")?.let(::File)
    private fun find(t: String): AccessibilityNodeInfo {
        // Compose, sistemin metinle aramasına cevap vermez; ağaç elle gezilir.
        fun look(n: AccessibilityNodeInfo?): AccessibilityNodeInfo? = if (n == null || n.text?.contains(t) == true) n else (0 until n.childCount).firstNotNullOfOrNull { look(n.getChild(it)) }
        for (i in 0..50) { look(inst.uiAutomation.rootInActiveWindow)?.let { return it }; SystemClock.sleep(200) }
        throw AssertionError("ekranda yok: $t")
    }
    private fun tap(t: String) { var n: AccessibilityNodeInfo? = find(t); while (n != null && !n.isClickable) n = n.parent; assertTrue(t, n!!.performAction(AccessibilityNodeInfo.ACTION_CLICK)); SystemClock.sleep(900) }
    private fun shoot(n: String) { val d = out ?: return; d.mkdirs(); inst.uiAutomation.takeScreenshot()?.let { b -> File(d, "$n.png").outputStream().use { b.compress(Bitmap.CompressFormat.PNG, 90, it) } } }

    @Test fun eskiYedekleAcilir() {
        inst.runOnMainSync {
            Store.loadSample(); assertTrue(Store.import(Store.export().replace(Regex("(\"reps\":\\d+),\"sets\":\\d+\\}"), "$1}")))
            assertTrue(Store.state.lifts.values.all { d -> d.values.all { it.sets == 0 } })
            Store.update { it.copy(onboarded = true, settings = it.settings.copy(theme = ThemeMode.LIGHT, lang = Language.TR)) }; Nav.stack.clear(); Nav.tab = Tab.PROGRESS
        }
        inst.targetContext.startActivity(Intent(inst.targetContext, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK))
        tap("Güç ve kas"); find("Kasların"); shoot("guc-hafta"); tap("1 ay"); find("Son 30 günde"); shoot("guc-ay")
    }
}
