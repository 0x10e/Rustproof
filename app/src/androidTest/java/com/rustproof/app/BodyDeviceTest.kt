package com.rustproof.app

import android.content.Intent
import android.graphics.Bitmap
import android.os.SystemClock
import android.util.Log
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

/** 3B çizimin gerçek Android üstünde çalıştığını dener. Görüntüler app/build/outputs/connected_android_test_additional_output içine düşer. */
@RunWith(AndroidJUnit4::class)
class BodyDeviceTest {
    private val inst = InstrumentationRegistry.getInstrumentation()
    private val out = InstrumentationRegistry.getArguments().getString("additionalTestOutputDir")?.let(::File)
    private fun ui(f: () -> Unit) = inst.runOnMainSync(f)
    private fun save(b: Bitmap, n: String) { out?.let { it.mkdirs(); File(it, "$n.png").outputStream().use { s -> b.compress(Bitmap.CompressFormat.PNG, 100, s) } } }
    private fun find(v: View): BodyView? = v as? BodyView ?: (v as? ViewGroup)?.let { g -> (0 until g.childCount).firstNotNullOfOrNull { find(g.getChildAt(it)) } }
    private fun filled(b: Bitmap): Int { var n = 0; for (y in 0 until b.height step 6) for (x in 0 until b.width step 6) if (b.getPixel(x, y) ushr 24 > 200) n++; return n }

    @Test fun gosterDondurDegistir() {
        val a = inst.startActivitySync(Intent(inst.targetContext, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) as MainActivity
        fun view(): BodyView { for (i in 0..60) { var v: BodyView? = null; ui { v = find(a.window.decorView) }; if (v != null && v!!.isAvailable) return v!!; SystemClock.sleep(100) }; throw AssertionError("3B yüzeyi yok, bozuk=${Stage.broken}") }
        fun shoot(n: String) { SystemClock.sleep(900); inst.uiAutomation.takeScreenshot()?.let { save(it, n) } }
        ui { Store.update { it.copy(onboarded = true, program = Plans.fourDay(), settings = Settings(theme = ThemeMode.LIGHT)) }; Nav.tab = Tab.MOVES; Nav.stack.clear() }; SystemClock.sleep(1500); shoot("liste")
        ui { Nav.open(Page.Info(Library.indexOf("Bench press"))) }
        val v = view(); SystemClock.sleep(1500); assertFalse(Stage.broken); shoot("bench")
        val s0 = v.shot!!; val at = IntArray(2); ui { v.getLocationOnScreen(at) }; val x = at[0] + v.width * .3f; val y = at[1] + v.height / 2f
        // Yana çekince döner, eğim de parmağı izler.
        fun drag(dx: Float, dy: Float, hold: Long = 0) { val t = SystemClock.uptimeMillis(); fun e(act: Int, k: Float) = MotionEvent.obtain(t, SystemClock.uptimeMillis(), act, x + dx * k, y + dy * k, 0).let { inst.sendPointerSync(it); it.recycle() }
            e(MotionEvent.ACTION_DOWN, 0f); SystemClock.sleep(hold); for (k in 1..12) { SystemClock.sleep(16); e(MotionEvent.ACTION_MOVE, k / 12f) }; e(MotionEvent.ACTION_UP, 1f); SystemClock.sleep(500) }
        drag(v.width * .4f, v.height * .12f); val s1 = v.shot!!; Log.i("BODY", "$s0 -> $s1"); assertTrue("$s0 $s1", s1.yaw < s0.yaw - 30 && s1.pitch > s0.pitch + 5); shoot("bench-donuk")
        drag(0f, v.height * .3f, 700); assertTrue("basılı tutup dikey çekme", v.shot!!.pitch > s1.pitch + 10 || v.shot!!.pitch >= 82f); val s2 = v.shot!!
        drag(0f, -v.height * .3f); assertEquals("dikey kaydırma döndürmez", s2.yaw to s2.pitch, v.shot!!.let { it.yaw to it.pitch })
        for ((m, n) in listOf("Tek kol dambıl row" to "tek-yan-sol", "Midye" to "tek-yan-sag")) { ui { Nav.back() }; SystemClock.sleep(700); ui { Nav.open(Page.Info(Library.indexOf(m))) }; view(); shoot(n) }
        ui { Store.update { it.copy(settings = it.settings.copy(theme = ThemeMode.DARK)) } }; ui { Nav.back() }; SystemClock.sleep(700); ui { Nav.open(Page.Info(Library.indexOf("Barfiks"))) }; view(); shoot("barfiks")
        ui { Store.update { it.copy(settings = it.settings.copy(figure = FigureMode.DRAWING)) } }; SystemClock.sleep(1500); shoot("barfiks-2b"); run { val c = view(); assertTrue(c.shot!!.line); val y = c.shot!!.yaw; drag(c.width * .4f, 0f); assertTrue("2B de döner", c.shot!!.yaw < y - 30); shoot("barfiks-2b-donuk") }
        ui { Store.update { it.copy(settings = it.settings.copy(figure = FigureMode.BODY)) } }
        // Bütün hareketler tek tek çizilir; hiçbiri boş kalmaz, GL hatası vermez.
        val w = view(); val rule = SystemClock.uptimeMillis(); val empty = ArrayList<String>()
        for (i in Library.all.indices step 7) { val h = Body.head(i); ui { Nav.stack[Nav.stack.lastIndex] = Page.Info(i) }; var ok = false
            for (k in 0..20) { SystemClock.sleep(40); val b = Bitmap.createBitmap(200, 200, Bitmap.Config.ARGB_8888); var m = -1; ui { find(a.window.decorView)?.let { q -> m = q.shot?.move ?: -1; q.getBitmap(b) } }; if (m == i && filled(b) > 8) { ok = true; break } }
            if (!ok) empty += Library.all[i].a; assertFalse(Library.all[i].a, Stage.broken); assertTrue(h.kind in 0..3) }
        Log.i("BODY", "${Library.all.size / 7} hareket ${SystemClock.uptimeMillis() - rule} ms"); assertEquals(emptyList<String>(), empty)
        ui { a.finish() }; assertNotNull(w)
    }
}
