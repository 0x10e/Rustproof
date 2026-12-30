package com.rustproof.app

import android.app.Application
import android.content.res.Configuration
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.drawable.AdaptiveIconDrawable
import android.graphics.drawable.AnimatedVectorDrawable
import android.util.TypedValue
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import org.robolectric.shadows.ShadowLooper
import java.io.File
import java.util.concurrent.TimeUnit
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.geometry.Size
import com.github.takahirom.roborazzi.captureScreenRoboImage

@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [36], qualifiers = "tr-rTR-xhdpi")
class OpeningTest {
    private val ctx: Application get() = RuntimeEnvironment.getApplication()

    @Test fun ikon() {
        val d = ctx.getDrawable(R.mipmap.ic_launcher) as AdaptiveIconDrawable
        assertNotNull(d.monochrome); assertNotNull(ctx.getDrawable(R.drawable.ic_notif))
        val b = Bitmap.createBitmap(216, 216, Bitmap.Config.ARGB_8888); d.setBounds(0, 0, 216, 216); d.draw(Canvas(b))
        File("../.shots/ikon.png").outputStream().use { b.compress(Bitmap.CompressFormat.PNG, 100, it) }
        assertEquals("ortada beyaz bar", 0xFFFFFFFF.toInt(), b.getPixel(108, 108)); assertEquals("zemin kırmızı", 0xFFD3231C.toInt(), b.getPixel(20, 108))
    }

    @Test fun acilisRengiTemayaUyar() {
        fun bg(style: Int, attr: Int, night: Boolean): TypedValue {
            val c = ctx.createConfigurationContext(Configuration(ctx.resources.configuration).apply { uiMode = if (night) Configuration.UI_MODE_NIGHT_YES else Configuration.UI_MODE_NIGHT_NO })
            return TypedValue().also { v -> assertTrue(c.resources.newTheme().apply { applyStyle(style, true) }.resolveAttribute(attr, v, true)) }
        }
        val a = android.R.attr.windowSplashScreenBackground; val white = -1; val black = 0xFF000000.toInt()
        for (night in listOf(false, true)) {
            assertEquals(if (night) black else white, bg(R.style.Theme_Rustproof, a, night).data)
            assertEquals(white, bg(R.style.OpeningLight, a, night).data); assertEquals(black, bg(R.style.OpeningDark, a, night).data)
            for (s in listOf(R.style.Theme_Rustproof, R.style.OpeningLight, R.style.OpeningDark))
                assertEquals(R.drawable.splash, bg(s, android.R.attr.windowSplashScreenAnimatedIcon, night).resourceId)
        }
    }

    /** Telefonda animasyonu ekran kartı yürütür; burada aynı dosyanın ilk ve son hali çizilir. */
    @Test fun animasyonBosBaslarLogoIleBiter() {
        val d = ctx.getDrawable(R.drawable.splash) as AnimatedVectorDrawable
        d.setBounds(0, 0, 576, 576)
        AnimatedVectorDrawable::class.java.getDeclaredMethod("forceAnimationOnUI").apply { isAccessible = true }.invoke(d)
        fun kare() = Bitmap.createBitmap(576, 576, Bitmap.Config.ARGB_8888).also { d.draw(Canvas(it)) }
        assertEquals("başta boş", 0, kare().getPixel(340, 160))
        d.start(); ShadowLooper.idleMainLooper(1000, TimeUnit.MILLISECONDS)
        val b = kare()
        assertEquals("bar", -1, b.getPixel(288, 288)); assertEquals("plaka", 0xFFD3231C.toInt(), b.getPixel(130, 288)); assertEquals("köşe boş", 0, b.getPixel(20, 20))
    }

    @Test fun animasyonTemadakiSureyeSigar() {
        val end = Regex("startOffset=\"(\\d+)\" android:duration=\"(\\d+)\"").findAll(File("src/main/res/drawable/splash.xml").readText()).maxOf { it.groupValues[1].toInt() + it.groupValues[2].toInt() }
        for (f in listOf("values", "values-night")) {
            val whole = Regex("AnimationDuration\">(\\d+)<").find(File("src/main/res/$f/styles.xml").readText())!!.groupValues[1].toInt()
            assertTrue("$f: $end / $whole", end in 600..whole && whole <= 1000)
        }
    }
}

/** Açılışın sonu: logo Bugün'deki plakaya iner ve onun yerini alarak kaybolur. */
class OpeningPlateTest : UiBase() {
    private var kalkti = false
    /** Sistemin 288 dp'lik logosu ekranın ortasındayken başlatır. */
    private fun baslat() { rule.mainClock.autoAdvance = false; rule.runOnUiThread { Opening.start(Rect(Offset(123f, 603f), Size(576f, 576f)), { kalkti = true }) }; rule.waitForIdle() }
    @OptIn(com.github.takahirom.roborazzi.ExperimentalRoborazziApi::class)
    private fun kareler(ad: String) = repeat(8) { captureScreenRoboImage("../.shots/$ad-$it.png"); rule.mainClock.advanceTimeBy(128) }

    @Test fun plakayaIner() {
        for (tema in listOf(ThemeMode.LIGHT, ThemeMode.DARK)) {
            sample(tema); val s = Opening.spot!!; assertTrue("plaka ekranda: ${s.at}", s.at.x in 380f..442f && s.at.y in 300f..1500f && s.r in 180f..220f)
            assertEquals(1f, Opening.plate); kalkti = false; baslat(); rule.mainClock.advanceTimeByFrame(); assertEquals("logo gelene kadar plaka yok", 0f, Opening.plate)
            kareler("acilis-$tema"); assertTrue("sistemin perdesi kalkar", kalkti); assertNull("iz kalmaz", Opening.icon); assertEquals(1f, Opening.plate); rule.mainClock.autoAdvance = true
        }
    }
    @Test fun plakaYoksaYerindeSilinir() {
        sample(ThemeMode.LIGHT); tap("Program"); assertNull(Opening.spot); baslat(); rule.mainClock.advanceTimeBy(500); assertTrue(kalkti); assertNull(Opening.icon)
    }
}
