package com.rustproof.app

import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.spring
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.*
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.*
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.rotate
import androidx.compose.ui.graphics.drawscope.scale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.core.content.res.ResourcesCompat
import kotlin.math.asin
import kotlin.math.cos
import kotlin.math.sin

/** Dolmakta olan plaka: her set bir dilim, hareketler arasında daha geniş boşluk. */
@Composable
fun PlateProgress(items: List<SetItem>, color: PlateColor, size: Dp, modifier: Modifier = Modifier, numberSize: Int = 56, showCount: Boolean = true) {
    val p = pal; val ink = color.ink; val done = items.count { it.done }
    val fills = items.map { s ->
        key(s.key) { animateFloatAsState(if (s.done) 1f else 0f, spring(dampingRatio = .62f, stiffness = 520f), label = "dilim") }
    }
    Box(modifier.size(size).clearAndSetSemantics { contentDescription = tx("{0} setin {1} tanesi tamam", items.size, done) }, contentAlignment = Alignment.Center) {
        Canvas(Modifier.fillMaxSize()) {
            if (items.isEmpty()) return@Canvas
            val r = this.size.minDimension / 2 * .97f; val n = items.size; val each = 360f / n
            fun gap(i: Int) = if (n < 2) 0f else if (items[i % n].ex.id != items[(i + n - 1) % n].ex.id) r * .062f else r * .024f
            items.forEachIndexed { i, _ ->
                val f = fills[i].value
                if (n == 1) {
                    drawCircle(p.raised, r * .845f, style = Stroke(r * .31f)); if (f > .01f) drawCircle(ink.main, r * .845f, alpha = f.coerceIn(0f, 1f), style = Stroke(r * .31f))
                } else {
                    val round = slice(r, i * each - 90, each, gap(i), gap(i + 1))
                    fun put(c: Color, a: Float = 1f) { drawPath(slicePath, c, a); drawPath(slicePath, c, a, Stroke(round * 2, join = StrokeJoin.Round)) }
                    put(p.raised)
                    // Yeni dilim hafif büyük gelir, yerine oturur.
                    if (f > .01f) scale(1f + (1f - f) * .1f) { if (f >= 1f) put(ink.main) else drawPath(slicePath, ink.main, f.coerceIn(0f, 1f)) }
                }
            }
        }
        if (showCount) Column(horizontalAlignment = Alignment.CenterHorizontally) {
            Text("$done", style = Type.plate(numberSize), color = p.ink)
            Text(tx("/ {0} set", items.size), style = Type.meta, color = p.muted)
        }
    }
}

private val slicePath = Path()
/** Bir dilim: kenarları komşusuna paralel, köşeleri yuvarlak. Yolu hazırlar, köşe yarıçapını döndürür. */
private fun DrawScope.slice(r: Float, start: Float, sweep: Float, before: Float, after: Float): Float {
    val inner = r * .69f
    val c = ((Math.toRadians(sweep.toDouble()).toFloat() * inner - (before + after) / 2) / 4).coerceIn(r * .007f, r * .041f)
    val o = r - c; val i = inner + c
    fun off(g: Float, q: Float) = Math.toDegrees(asin(((g / 2 + c) / q).coerceAtMost(1f)).toDouble()).toFloat()
    val a = start + off(before, o); val b = start + sweep - off(after, o)
    val a2 = start + off(before, i); val b2 = maxOf(a2 + .01f, start + sweep - off(after, i))
    slicePath.rewind()
    slicePath.arcTo(Rect(center, o), a, b - a, true); slicePath.arcTo(Rect(center, i), b2, a2 - b2, false); slicePath.close()
    return c
}

/** Takvimdeki ve programdaki plaka. record boşsa planlanan gün: yalnızca halka. */
@Composable
fun Plate(status: Status?, color: PlateColor, size: Dp, modifier: Modifier = Modifier, pr: Boolean = false, name: String? = null, day: String? = null) {
    val p = pal; val ctx = LocalContext.current
    val face = remember { ResourcesCompat.getFont(ctx, R.font.archivo) }
    Canvas(modifier.size(size)) {
        val full = this.size.minDimension / 2
        if (status == null || status == Status.PAUSED) {
            drawCircle(if (status == null) color.ink.main else p.raised, full * .8f, style = Stroke(full * (if (status == null) .17f else .34f)))
            return@Canvas
        }
        val rust = status == Status.MISSED
        val r = if (status == Status.SHORT) full * .78f else full
        val main = if (rust) Color(0xFF8C4A27) else color.ink.main
        val deep = if (rust) Color(0xFF5C3018) else color.ink.deep
        drawCircle(main, r)
        if (rust) {
            // Pas: düzensiz, mat oyuklar. Konumlar sabit ki her çizimde aynı plaka olsun.
            for (j in 0 until 34) {
                val ang = j * 2.39996f; val d = r * (.47f + .47f * ((j * 37 % 34) / 34f))
                drawCircle(if (j % 3 == 0) Color(0xFFB5683C) else deep, r * (.03f + .012f * (j * 7 % 6)), center + Offset(cos(ang) * d, sin(ang) * d), alpha = .7f)
            }
        } else {
            val s = Color.White
            drawCircle(Brush.sweepGradient(0f to s.copy(alpha = 0f), .12f to s.copy(alpha = .16f), .25f to s.copy(alpha = 0f), .5f to s.copy(alpha = 0f), .62f to s.copy(alpha = .16f), .75f to s.copy(alpha = 0f), 1f to s.copy(alpha = 0f), center = center), r)
            drawCircle(deep, r * .86f, style = Stroke(r * .028f))
        }
        drawCircle(deep, r * .46f)
        val steel = if (p.dark) listOf(Color(0xFFBDBDBD), Color(0xFF6E6E70)) else listOf(Color(0xFFF7F7F7), Color(0xFFBDBDBB))
        val dull = listOf(Color(0xFF9C7A68), Color(0xFF6B4A3A))
        drawCircle(Brush.linearGradient(if (rust) dull else steel, center - Offset(r * .3f, r * .3f), center + Offset(r * .3f, r * .3f)), r * .37f)
        drawCircle(if (pr) deep else p.bg, r * .15f)
        if (pr) star(center, r * .13f, Color.White)
        if (name != null) {
            val paint = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
                typeface = face; textAlign = android.graphics.Paint.Align.CENTER; letterSpacing = .02f; fontVariationSettings = "'wdth' 120, 'wght' 750"
                this.color = (if (rust) Color(0xFFE9C3AB) else color.ink.text).toArgb(); textSize = r * .145f
            }
            val rr = r * .60f
            val room = (Math.PI * rr * .92).toFloat()
            val text = upper(name); val w = paint.measureText(text); if (w > room) paint.textSize *= room / w
            val top = android.graphics.Path().apply { addArc(center.x - rr, center.y - rr, center.x + rr, center.y + rr, 180f, 180f) }
            drawContext.canvas.nativeCanvas.drawTextOnPath(text, top, 0f, 0f, paint)
            if (day != null) {
                val rb = r * .73f; paint.textSize = r * .125f
                val bottom = android.graphics.Path().apply { addArc(center.x - rb, center.y - rb, center.x + rb, center.y + rb, 180f, -180f) }
                drawContext.canvas.nativeCanvas.drawTextOnPath(upper(shortDate(day)) + " " + day.take(4), bottom, 0f, 0f, paint)
            }
        }
    }
}

private fun DrawScope.star(c: Offset, r: Float, color: Color) {
    val path = Path()
    for (i in 0 until 10) {
        val a = Math.toRadians(-90.0 + i * 36); val q = if (i % 2 == 0) r else r * .45f
        val x = c.x + cos(a).toFloat() * q; val y = c.y + sin(a).toFloat() * q
        if (i == 0) path.moveTo(x, y) else path.lineTo(x, y)
    }
    path.close(); drawPath(path, color)
}

/** Plaka hesabı yalnızca halterle yapılan hareketlerde anlamlı; kablo, dambıl ve makinede gösterilmez. */
fun usesBar(name: String) = Library.find(name)?.let { it.q == "Halter" } ?: Regex("barbell|bench|squat|deadlift|omuz press|hip thrust|skull|halter", RegexOption.IGNORE_CASE).containsMatchIn(name)

/** Barın bir yanına takılacak plakalar. 20 kiloluk bar varsayılır. */
fun platesPerSide(total: Double, bar: Double = 20.0): List<Double>? {
    var left = (total - bar) / 2
    if (left < 0) return null
    val out = ArrayList<Double>()
    for (p in listOf(25.0, 20.0, 15.0, 10.0, 5.0, 2.5, 1.25)) while (left >= p - 1e-6) { out += p; left -= p }
    return if (left > .01) null else out
}

@Composable
fun BarSide(plates: List<Double>, modifier: Modifier = Modifier) {
    val p = pal
    Canvas(modifier.fillMaxWidth().height(72.dp)) {
        val y = center.y; val w = 13.dp.toPx(); var x = 46.dp.toPx()
        drawRoundRect(p.muted, Offset(0f, y - 3.dp.toPx()), Size(x + plates.size * (w + 3.dp.toPx()) + 40.dp.toPx(), 6.dp.toPx()), CornerRadius3)
        drawRoundRect(p.muted, Offset(x - 9.dp.toPx(), y - 9.dp.toPx()), Size(6.dp.toPx(), 18.dp.toPx()), CornerRadius3)
        for (k in plates) {
            val (c, h) = when (k) {
                25.0 -> PlateColor.RED.ink.main to 1f; 20.0 -> PlateColor.BLUE.ink.main to 1f; 15.0 -> PlateColor.YELLOW.ink.main to .86f
                10.0 -> PlateColor.GREEN.ink.main to .72f; 5.0 -> (if (p.dark) Color(0xFFE4E4E2) else Color(0xFFB9B9B6)) to .54f
                2.5 -> PlateColor.RED.ink.main to .42f; else -> p.muted to .34f
            }
            val hh = size.height * h
            drawRoundRect(c, Offset(x, y - hh / 2), Size(w, hh), CornerRadius3); x += w + 3.dp.toPx()
        }
    }
}
private val CornerRadius3 = androidx.compose.ui.geometry.CornerRadius(6f, 6f)
