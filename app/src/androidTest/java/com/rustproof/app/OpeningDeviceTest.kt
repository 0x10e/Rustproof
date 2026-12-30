package com.rustproof.app

import android.app.ActivityOptions
import android.content.Intent
import android.graphics.Bitmap
import android.os.Build
import android.os.SystemClock
import android.window.SplashScreen
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

/** Sistemin açılışından Bugün'deki plakaya geçişi gerçek Android'de oynatır ve kare kare kaydeder. */
@RunWith(AndroidJUnit4::class)
class OpeningDeviceTest {
    private val inst = InstrumentationRegistry.getInstrumentation()
    private val out = InstrumentationRegistry.getArguments().getString("additionalTestOutputDir")?.let(::File)

    @Test fun logoPlakayaIner() {
        inst.runOnMainSync { Store.update { it.copy(onboarded = true, program = mapOf(weekday(Store.today) to Plans.fourDay().getValue(1)), history = emptyMap(), settings = Settings(theme = ThemeMode.LIGHT, lang = Language.TR)) }; Nav.stack.clear(); Nav.tab = Tab.TODAY }
        val how = if (Build.VERSION.SDK_INT >= 33) ActivityOptions.makeBasic().setSplashScreenStyle(SplashScreen.SPLASH_SCREEN_STYLE_ICON).toBundle() else null
        inst.targetContext.startActivity(Intent(inst.targetContext, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK), how)
        val t0 = SystemClock.uptimeMillis(); val all = ArrayList<Pair<Long, Bitmap>>(); var moving = 0
        while (SystemClock.uptimeMillis() - t0 < 5000 && !(moving > 0 && Opening.icon == null)) { inst.uiAutomation.takeScreenshot()?.let { all += SystemClock.uptimeMillis() - t0 to it }; if (Opening.icon != null) moving++ }
        SystemClock.sleep(300); inst.uiAutomation.takeScreenshot()?.let { all += SystemClock.uptimeMillis() - t0 to it }
        out?.let { d -> d.mkdirs(); for ((t, b) in all) File(d, "acilis-%05d.png".format(t)).outputStream().use { s -> b.compress(Bitmap.CompressFormat.PNG, 90, s) } }
        assertTrue("geçiş oynamadı, ${all.size} kare", moving > 0); assertNull(Opening.icon); assertEquals(1f, Opening.plate)
    }
}
