package com.rustproof.app

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.CubicBezierEasing
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.geometry.lerp
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.translate
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.layout.positionInWindow
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.util.lerp

/**
 * Açılışın sonu: sistemin animasyonu bitince aynı logo uygulamanın içinde çizilir, Bugün'deki plakanın
 * üstüne iner, onun halkasına dönüşür ve yerini ona bırakır. Ekranda plaka yoksa olduğu yerde silinir.
 */
object Opening {
    class Spot(val at: Offset, val r: Float, val hole: Float, val color: Color)
    /** Sistemin logosunun penceredeki yeri; boşsa süren bir açılış yok. */
    var icon by mutableStateOf<Rect?>(null)
    var spot: Spot? = null
    var t by mutableFloatStateOf(0f)
    /** Logo burada da çizildikten sonra sırayla yapılacaklar: sistemin perdesi bunlarla kalkar. */
    var steps: List<() -> Unit> = emptyList()
    fun start(at: Rect, vararg then: () -> Unit) { t = 0f; steps = then.toList(); icon = at }

    private val Soft = CubicBezierEasing(.3f, 0f, .15f, 1f)
    fun part(from: Float, to: Float) = Soft.transform(((t - from) / (to - from)).coerceIn(0f, 1f))
    /** Logo yerine varana kadar plakanın kendisi görünmez. */
    val plate get() = if (icon == null || spot == null) 1f else part(.55f, .95f)
}

/** Logonun ineceği plaka. r ve hole: halkanın dış ve iç yarıçapı, kutunun yarısına ve r'ye oranla. */
@Composable
fun Modifier.landing(color: Color, r: Float = 1f, hole: Float = 0f): Modifier {
    DisposableEffect(Unit) { onDispose { Opening.spot = null } }
    return onGloballyPositioned { val h = it.size.width / 2f; Opening.spot = Opening.Spot(it.positionInWindow() + Offset(h, h), h * r, hole, color) }
        .graphicsLayer { alpha = Opening.plate }
}

@Composable
fun OpeningLogo() {
    val icon = Opening.icon ?: return
    val spot = remember(icon) { Opening.spot }; val logo = painterResource(R.drawable.ic_fg); val bg = pal.bg
    LaunchedEffect(icon) {
        for (f in Opening.steps + {}) { repeat(2) { withFrameNanos { } }; f() }
        Animatable(0f).animateTo(1f, tween(if (spot == null) 240 else 760, easing = LinearEasing)) { Opening.t = value }
        Opening.icon = null
    }
    Canvas(Modifier.fillMaxSize()) {
        val o = Opening; val r0 = icon.width * 34 / 108 // logonun plakası 108'lik çizimde 34 yarıçaplı
        if (spot == null) {
            val a = 1f - o.t; val k = 1f + o.part(0f, 1f) * .12f; val s = icon.width * k
            drawRect(bg, alpha = a); drawCircle(Red, r0 * k, icon.center, a)
            translate(icon.center.x - s / 2, icon.center.y - s / 2) { with(logo) { draw(Size(s, s), a) } }
            return@Canvas
        }
        val go = o.part(0f, .7f); val open = o.part(.35f, .85f)
        val c = lerp(icon.center, spot.at, go); val r = lerp(r0, spot.r, go); val hole = r * spot.hole * open; val s = r * 108 / 34
        drawRect(bg, alpha = 1f - o.part(0f, .5f))
        drawCircle(lerp(Red, spot.color, open), (r + hole) / 2, c, 1f - o.part(.75f, 1f), Stroke(r - hole))
        translate(c.x - s / 2, c.y - s / 2) { with(logo) { draw(Size(s, s), 1f - o.part(.25f, .6f)) } }
    }
}
private val Red = Color(0xFFD3231C)
