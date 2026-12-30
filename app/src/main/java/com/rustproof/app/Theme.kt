package com.rustproof.app

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.graphics.vector.addPathNodes
import androidx.compose.ui.text.ExperimentalTextApi
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontVariation
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import java.text.NumberFormat
import java.util.Locale

@Immutable class Palette(val bg: Color, val surface: Color, val raised: Color, val line: Color, val ink: Color, val muted: Color, val rust: Color, val dark: Boolean)

private val Light = Palette(Color(0xFFFFFFFF), Color(0xFFF4F4F2), Color(0xFFE6E6E3), Color(0xFFE6E6E3), Color(0xFF121212), Color(0xFF62625F), Color(0xFF8C4A27), false)
private val Dark = Palette(Color(0xFF000000), Color(0xFF161617), Color(0xFF2A2A2C), Color(0xFF242426), Color(0xFFF5F5F3), Color(0xFF9D9D9A), Color(0xFFC77A50), true)
val LocalPalette = staticCompositionLocalOf { Light }
val pal: Palette @Composable @ReadOnlyComposable get() = LocalPalette.current

/** Halterdeki yarışma plakalarının renkleri: 25, 20, 15 ve 10 kilo. */
class PlateInk(val main: Color, val deep: Color, val text: Color, private val tr: String) { val label get() = tx(tr) }
val PlateColor.ink get() = when (this) {
    PlateColor.RED -> PlateInk(Color(0xFFD3231C), Color(0xFF9C1510), Color.White, "Kırmızı")
    PlateColor.BLUE -> PlateInk(Color(0xFF1660C4), Color(0xFF0D428B), Color.White, "Mavi")
    PlateColor.YELLOW -> PlateInk(Color(0xFFF2B80C), Color(0xFFBE8C00), Color(0xFF111111), "Sarı")
    PlateColor.GREEN -> PlateInk(Color(0xFF168344), Color(0xFF0C5A2D), Color.White, "Yeşil")
    PlateColor.BLACK -> PlateInk(Color(0xFF4C4C4E), Color(0xFF2E2E30), Color.White, "Siyah")
}

/** Tek aile: Archivo. Geniş kesimi yalnızca plaka sayısında ve plakanın üstündeki yazıda kullanılır. */
@OptIn(ExperimentalTextApi::class)
private fun archivo(w: Int, width: Float) = Font(R.font.archivo, FontWeight(w), variationSettings = FontVariation.Settings(FontVariation.weight(w), FontVariation.width(width)))
private val Text = FontFamily(archivo(400, 100f), archivo(500, 100f), archivo(600, 100f))
private val Wide = FontFamily(archivo(600, 114f))

object Type {
    private fun t(size: Int, line: Int, w: Int, family: FontFamily = Text) = TextStyle(fontFamily = family, fontSize = size.sp, lineHeight = line.sp, fontWeight = FontWeight(w), fontFeatureSettings = "tnum")
    val title = t(26, 32, 600)
    val head = t(18, 24, 600)
    val item = t(16, 24, 500)
    val body = t(16, 24, 400)
    val meta = t(14, 20, 400)
    val label = t(12, 16, 500)
    val hero = t(40, 48, 600)
    val big = t(26, 32, 600)
    fun number(size: Int) = t(size, size + 4, 600)
    fun plate(size: Int) = t(size, size + 4, 600, Wide)
}

@Composable
fun RustproofTheme(mode: ThemeMode, content: @Composable () -> Unit) {
    val dark = when (mode) { ThemeMode.LIGHT -> false; ThemeMode.DARK -> true; ThemeMode.SYSTEM -> isSystemInDarkTheme() }
    val p = if (dark) Dark else Light
    val base = if (dark) darkColorScheme() else lightColorScheme()
    val scheme = base.copy(
        primary = p.ink, onPrimary = p.bg, primaryContainer = p.raised, onPrimaryContainer = p.ink, secondaryContainer = p.raised, onSecondaryContainer = p.ink,
        tertiaryContainer = p.raised, onTertiaryContainer = p.ink, background = p.bg, onBackground = p.ink, surface = p.bg, onSurface = p.ink, onSurfaceVariant = p.muted,
        surfaceContainerLowest = p.bg, surfaceContainerLow = p.bg, surfaceContainer = p.surface, surfaceContainerHigh = p.surface, surfaceContainerHighest = p.raised,
        outline = p.muted, outlineVariant = p.line, inverseSurface = p.ink, inverseOnSurface = p.bg, inversePrimary = p.bg,
    )
    CompositionLocalProvider(LocalPalette provides p) {
        MaterialTheme(colorScheme = scheme) { CompositionLocalProvider(LocalContentColor provides p.ink, LocalTextStyle provides Type.body, content = content) }
    }
}

object Icons {
    private fun icon(d: String, w: Float = 2f) = ImageVector.Builder(defaultWidth = 24.dp, defaultHeight = 24.dp, viewportWidth = 24f, viewportHeight = 24f)
        .addPath(addPathNodes(d), stroke = SolidColor(Color.Black), strokeLineWidth = w, strokeLineCap = StrokeCap.Round, strokeLineJoin = StrokeJoin.Round).build()
    val moves = icon("M7 6v12M17 6v12M3.500 9v6M20.500 9v6M7 12h10")
    val info = icon("M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18M12 11v5M12 8v.01")
    val play = icon("M8 5.500v13l10-6.500z")
    val pause = icon("M8 5.500v13M16 5.500v13")
    val today = icon("M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18M12 9a3 3 0 1 0 0 6a3 3 0 1 0 0-6")
    val program = icon("M4 6h16M4 12h16M4 18h9")
    val progress = icon("M3 17l6-6l4 4l8-9M15 6h6v6")
    val history = icon("M6 5h12a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2h-12a2 2 0 0 1-2-2v-11a2 2 0 0 1 2-2M4 10h16M8 3v4M16 3v4")
    val settings = icon("M3 7h8M17 7h4M3 17h4M13 17h8M14 4a3 3 0 1 0 0 6a3 3 0 1 0 0-6M10 14a3 3 0 1 0 0 6a3 3 0 1 0 0-6")
    val check = icon("M4 12.5l5.500 5.500L20 6.500", 2.8f)
    val plus = icon("M12 5v14M5 12h14")
    val minus = icon("M5 12h14")
    val close = icon("M6 6l12 12M18 6L6 18")
    val back = icon("M19 12H5M11 6l-6 6l6 6")
    val chevron = icon("M9 5l7 7l-7 7")
    val down = icon("M6 9l6 6l6-6")
    val up = icon("M6 15l6-6l6 6")
    val trash = icon("M4 7h16M9 7V4h6v3M6.500 7l1 13h9l1-13")
    val undo = icon("M8 5L4 9l4 4M4 9h10a5.500 5.500 0 0 1 0 11h-4", 2f)
    val bell = icon("M6 16v-5a6 6 0 0 1 12 0v5l1.500 2h-15ZM10 21h4")
}

private val numbers = listOf(Lang.TURKISH, Locale.US).map { l -> NumberFormat.getNumberInstance(l).apply { maximumFractionDigits = 2 } }
fun num(v: Number): String = numbers[if (Lang.en) 1 else 0].format(v)
fun signed(v: Double): String = (if (v > 0.04) "+" else if (v < -0.04) "−" else "") + num(kotlin.math.abs(Math.round(v * 10) / 10.0))
/** "60 kg × 8", "12 tekrar" ya da "40 sn". Birim hareketin kendisinden gelir. */
fun load(kg: Double, reps: Int, name: String): String { val u = Library.unit(name); return if (kg > 0) "${num(kg)} kg × $reps" + (if (u == "tekrar") "" else " ${tx(u)}") else "$reps ${tx(u)}" }
private val DAYS = listOf("Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar")
val DAYS_SHORT get() = listOf(tx("Pzt"), tx("Sal"), tx("Çar"), tx("Per"), tx("Cum"), tx("Cmt"), tx("Paz"))
private val MONTHS = listOf("Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık")
fun dayName(w: Int) = tx(DAYS[w - 1])
private fun month(m: Int) = tx(MONTHS[m - 1])
/** "30 Ara" ya da "Dec 30" */
fun shortDate(d: String) = date(d).let { val m = month(it.monthValue).take(3); if (Lang.en) "$m ${it.dayOfMonth}" else "${it.dayOfMonth} $m" }
/** "30 Aralık Çarşamba" ya da "Wednesday, December 30" */
fun longDate(d: String) = date(d).let { val m = month(it.monthValue); val w = dayName(it.dayOfWeek.value); if (Lang.en) "$w, $m ${it.dayOfMonth}" else "${it.dayOfMonth} $m $w" }
fun monthYear(d: String) = date(d).let { "${month(it.monthValue)} ${it.year}" }
fun upper(s: String) = s.uppercase(Lang.locale)
fun lower(s: String) = s.lowercase(Lang.locale)
