package com.rustproof.app

import androidx.compose.foundation.*
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.drawText
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.unit.dp
import kotlin.math.abs
import kotlin.math.ceil
import kotlin.math.floor

private class Pt(val day: String, val v: Double, val note: String)

@Composable
fun ProgressScreen() {
    var tab by remember { mutableIntStateOf(0) }
    var range by remember { mutableIntStateOf(90) }
    var days by remember { mutableIntStateOf(7) }
    var pick by remember { mutableStateOf<String?>(null) }
    val scroll = rememberScrollState()
    LaunchedEffect(Nav.askWeight) { if (Nav.askWeight) tab = 0 }
    LaunchedEffect(tab) { scroll.scrollTo(0) }
    Column(Modifier.fillMaxSize().verticalScroll(scroll).padding(horizontal = 24.dp).padding(bottom = 24.dp)) {
        Header(tx("Gelişim")) { Nav.open(Page.Settings) }
        Segments(listOf(0 to tx("Vücut kilom"), 1 to tx("Kaldırdığım"), 2 to tx("Güç ve kas")), tab) { tab = it }
        Spacer(Modifier.height(24.dp))
        when (tab) {
            0 -> BodyWeight(range) { range = it }
            1 -> Lifts(range, pick, { pick = it }) { range = it }
            else -> Strength(days, { days = it }) { pick = it; tab = 1 }
        }
    }
}

@Composable
private fun ColumnScope.BodyWeight(range: Int, onRange: (Int) -> Unit) {
    val st = Store.state; val today = Store.today
    val all = st.weights.toSortedMap().filterKeys { it <= today }.map { Pt(it.key, it.value, "") }
    val now = all.lastOrNull(); val goal = st.settings.goalKg
    var goalSheet by remember { mutableStateOf(false) }
    var heightSheet by remember { mutableStateOf(false) }
    if (now == null) {
        Text(tx("İlk tartını ekle"), style = Type.head)
        Text(tx("Haftada bir iki kez, sabah aç karnına tartılman yeter."), Modifier.padding(top = 4.dp, bottom = 24.dp), style = Type.body, color = pal.muted)
    } else {
        val pts = all.filter { it.day > plus(today, -range) }.ifEmpty { listOf(now) }
        Text("${num(now.v)} kg", style = Type.hero)
        val d = now.v - pts.first().v
        Text(buildString {
            append(if (pts.size > 1) tx("{0} kg, {1} tarihinden beri", signed(d), shortDate(pts.first().day)) else shortDate(now.day))
            if (goal != null) append(if (abs(goal - now.v) < .05) tx(". Hedefindesin.") else tx(". Hedefe {0} kg.", num(Math.round(abs(goal - now.v) * 10) / 10.0)))
        }, Modifier.padding(top = 4.dp), style = Type.meta, color = pal.muted)
        Chart(pts, "kg", goal, PlateColor.BLUE)
        Ranges(range, onRange)
        Spacer(Modifier.height(24.dp))
    }
    Btn(if (st.weights[today] != null) tx("Bugünkü kiloyu düzelt") else tx("Kilo ekle"), { Nav.askWeight = true }, Modifier.fillMaxWidth(), icon = if (st.weights[today] == null) Icons.plus else null)
    Spacer(Modifier.height(8.dp))
    ListRow(tx("Hedef kilo"), value = goal?.let { "${num(it)} kg" } ?: tx("Yok"), trail = { Icon(Icons.chevron, null, Modifier.size(20.dp), tint = pal.muted) }) { goalSheet = true }
    Line()
    BmiBlock(now?.v, st.settings.heightCm) { heightSheet = true }
    if (all.isNotEmpty()) {
        Section(tx("Tartılar"))
        val shown = all.takeLast(8)
        for (i in shown.indices.reversed()) {
            val e = shown[i]; val prev = all.getOrNull(all.size - shown.size + i - 1)
            ListRow(longDate(e.day), prev?.let { signed(e.v - it.v).let { s -> if (s == "0") tx("Değişmedi") else "$s kg" } }, "${num(e.v)} kg", trail = { IconBtn(Icons.trash, tx("{0} tartısını sil", longDate(e.day)), Modifier.offset(x = 12.dp), tint = pal.muted) { Nav.change(tx("Tartı silindi.")) { it.copy(weights = it.weights - e.day) } } })
            Line()
        }
    }
    if (Nav.askWeight) NumberSheet(tx("Bugün kaç kilosun?"), now?.v, "kg", true, 400.0, 20.0, onClose = { Nav.askWeight = false }) { v ->
        Store.update { it.copy(weights = it.weights + (today to v), snooze = it.snooze - "WEIGH") }; Fx.weight(); Reminders.cancel(App.ctx, Kind.WEIGH); Nav.say(tx("Kilon kaydedildi."))
    }
    if (heightSheet) NumberSheet(tx("Boyun kaç santim?"), st.settings.heightCm?.toDouble(), "cm", false, 230.0, 120.0, onClose = { heightSheet = false }) { v -> Store.update { it.copy(settings = it.settings.copy(heightCm = v.toInt())) } }
    if (goalSheet) NumberSheet(tx("Hedef kilo"), goal ?: now?.v, "kg", true, 400.0, 20.0, onClose = { goalSheet = false }) { v -> Store.update { it.copy(settings = it.settings.copy(goalKg = v)) } }
}

/** Kilo ve boydan vücut kitle indeksi. Kasla yağı ayırmadığı açıkça yazılır. */
@Composable
private fun BmiBlock(kg: Double?, cm: Int?, onHeight: () -> Unit) {
    val go: @Composable () -> Unit = { Icon(Icons.chevron, null, Modifier.size(20.dp), tint = pal.muted) }
    if (kg == null || cm == null) { ListRow(tx("Vücut kitle indeksi"), if (cm == null) tx("Hesaplamak için boyunu gir") else tx("Önce kilonu gir"), cm?.let { "$it cm" }, trail = go, onClick = onHeight); Line(); return }
    val b = Bmi(kg, cm); val p = pal; val tm = rememberTextMeasurer(); val lab = Type.label.copy(color = p.muted)
    Section(tx("Vücut kitle indeksi"))
    Text(num(b.value), style = Type.hero)
    Text(tx("{0}. {1} cm boy için normal aralık {2}-{3} kg.", b.label, cm, num(b.low), num(b.high)), Modifier.padding(top = 4.dp), style = Type.meta, color = p.muted)
    Canvas(Modifier.fillMaxWidth().padding(top = 24.dp).height(32.dp)) {
        val h = 8.dp.toPx(); val r = CornerRadius(h / 2); fun x(v: Double) = ((v - 15) / 20).coerceIn(0.0, 1.0).toFloat() * size.width
        drawRoundRect(p.raised, size = Size(size.width, h), cornerRadius = r)
        for (v in listOf(18.5, 25.0, 30.0)) {
            drawRect(p.bg, Offset(x(v), 0f), Size(2.dp.toPx(), h))
            val m = tm.measure(num(v), lab); drawText(m, topLeft = Offset(x(v) - m.size.width / 2, 16.dp.toPx()))
        }
        val c = Offset(x(b.value).coerceIn(h, size.width - h), h / 2); drawCircle(p.bg, 10.dp.toPx(), c); drawCircle(p.ink, 8.dp.toPx(), c)
    }
    Text(tx("Kilonun boyunun karesine bölümüdür, 18 yaş üstü için geçerlidir. Kasla yağı ayırmaz; kaslıysan olduğundan yüksek çıkar."), Modifier.padding(top = 16.dp, bottom = 8.dp), style = Type.meta, color = p.muted)
    ListRow(tx("Boy"), value = "$cm cm", trail = go, onClick = onHeight)
    Line()
}

@Composable
private fun ColumnScope.Lifts(range: Int, pick: String?, onPick: (String) -> Unit, onRange: (Int) -> Unit) {
    val st = Store.state; val today = Store.today
    var sheet by remember { mutableStateOf(false) }
    val names = st.lifts.filterValues { it.isNotEmpty() }.keys.sortedBy(::moveName)
    if (names.isEmpty()) {
        Text(tx("Henüz kayıt yok"), style = Type.head)
        Text(tx("Bir antrenman bitir, her hareketin burada grafiğe dönüşür."), Modifier.padding(top = 4.dp), style = Type.body, color = pal.muted)
        return
    }
    val n = pick?.takeIf { it in names } ?: st.program.values.flatMap { it.exercises }.map { it.name }.firstOrNull { it in names } ?: names.first()
    val h = st.lifts[n]!!.toSortedMap(); val kg = h.values.any { it.kg > 0 }; val b = st.best[n]!!
    val all = h.map { (d, l) -> if (kg) Pt(d, l.kg, " × ${l.reps}") else Pt(d, l.reps.toDouble(), "") }
    val pts = all.filter { it.day > plus(today, -range) }.ifEmpty { listOf(all.last()) }
    Row(Modifier.clip(RoundedCornerShape(12.dp)).background(pal.surface).clickable(role = Role.Button, onClickLabel = tx("Hareket seç")) { sheet = true }.heightIn(min = 48.dp).padding(start = 16.dp, end = 16.dp), verticalAlignment = Alignment.CenterVertically) {
        Text(moveName(n), style = Type.item); Icon(Icons.down, null, Modifier.padding(start = 8.dp).size(20.dp), tint = pal.muted)
    }
    Spacer(Modifier.height(16.dp))
    Text(load(b.kg, b.reps, n), style = Type.hero)
    Text(tx("Rekorun, {0}", shortDate(b.at)) + if (kg && b.kg != b.first) tx(". İlk günden beri {0} kg.", signed(b.kg - b.first)) else "", Modifier.padding(top = 4.dp), style = Type.meta, color = pal.muted)
    val color = st.program.values.firstOrNull { w -> w.exercises.any { it.name == n } }?.color ?: PlateColor.RED
    Chart(pts, if (kg) "kg" else tx(Library.unit(n)), null, color)
    Ranges(range, onRange)
    Section(tx("Rekorların"))
    for ((name, r) in st.best.entries.sortedByDescending { it.value.kg }) {
        ListRow(moveName(name), if (r.kg != r.first) "${signed(r.kg - r.first)} kg, ${shortDate(r.at)}" else shortDate(r.at), load(r.kg, r.reps, name)) { onPick(name) }
        Line()
    }
    if (sheet) Sheet({ sheet = false }) {
        Text(tx("Hareket seç"), style = Type.head)
        LazyColumn(Modifier.heightIn(max = 460.dp)) { items(names) { x -> ListRow(moveName(x), trail = { if (x == n) Icon(Icons.check, tx("Seçili"), Modifier.size(20.dp)) }, modifier = Modifier.heightIn(min = 52.dp)) { onPick(x); sheet = false } } }
    }
}

/** Güç ve kas: son hafta ya da ayın bir öncekine göre farkı. */
@Composable
private fun ColumnScope.Strength(days: Int, onDays: (Int) -> Unit, onMove: (String) -> Unit) {
    val st = Store.state; val today = Store.today; val p = pal
    val all = remember(st.lifts, st.weights, st.program, today, days) { (0..5).map { i -> plus(today, -days * i) }.map { it to st.gains(it, days) }.takeWhile { (d) -> st.lifts.values.any { l -> l.keys.any { it <= d } } } }
    val g = all.firstOrNull()?.second
    val good = if (p.dark) Color(0xFF2FA862) else PlateColor.GREEN.ink.main
    fun tone(v: Double) = if (v > .04) good else if (v < -.04) p.rust else p.muted
    if (g == null || g.moves.isEmpty()) {
        Text(tx("Henüz karşılaştırma yok"), style = Type.head)
        Text(tx("Aynı hareketi iki ayrı günde yapınca kaç kilo fark attığın burada görünür."), Modifier.padding(top = 4.dp), style = Type.body, color = p.muted)
    } else {
        Text("${signed(g.kg)} kg", style = Type.hero)
        Text(tx("Son {0} günde hareketlerinin toplam farkı.", days) + " " + tx("{0} hareketin {1} tanesinde güçlendin.", g.moves.size, g.moves.count { it.up }) + (g.percent?.let { " " + tx("Ortalama güç farkın {0}.", percent(it)) } ?: ""), Modifier.padding(top = 4.dp), style = Type.meta, color = p.muted)
        val bars = all.filter { it.second.moves.isNotEmpty() }.reversed()
        if (bars.size > 1) Bars(bars.map { shortDate(it.first) to it.second.kg })
    }
    Segments(modifier = Modifier.padding(top = 16.dp), options = listOf(7 to tx("1 hafta"), 30 to tx("1 ay")), selected = days, onSelect = onDays)
    if (g == null || g.moves.isEmpty()) return
    Section(tx("Kasların"))
    for (m in g.muscles) {
        ListRow(Library.muscles.getValue(m.muscle), m.sets?.let { s -> if (m.before == null) tx("{0} set", s) else if (days == 7) tx("{0} set, önceki hafta {1}", s, m.before) else tx("{0} set, önceki ay {1}", s, m.before) },
            trail = m.percent?.let { v -> { Text(percent(v), style = Type.item, color = tone(v)) } })
        Line()
    }
    g.body?.let { b ->
        ListRow(tx("Vücut kilon"), if (days > 7) g.percent?.let { bodyNote(b, it) } else null, trail = { Text("${signed(b)} kg", style = Type.item) })
        Line()
    }
    Text(tx("Kas kütlesi antrenmandan ölçülemez. Yüzde, o kası çalıştıran hareketlerdeki güç farkıdır. Gücün ve setlerin artıyorsa kasın da büyüyor olması muhtemeldir."), Modifier.padding(top = 16.dp), style = Type.meta, color = p.muted)
    Section(tx("Hareketlerin"))
    for (m in g.moves) {
        val from = load(m.from.kg, m.from.reps, m.name); val to = load(m.to.kg, m.to.reps, m.name)
        ListRow(moveName(m.name), if (from == to) to else "$from → $to", trail = {
            Text(if (m.kg != 0.0) "${signed(m.kg)} kg" else if (m.reps != 0) "${signed(m.reps.toDouble())} ${tx(Library.unit(m.name))}" else tx("Değişmedi"), style = Type.item, color = if (m.up) good else if (m.down) p.rust else p.muted)
        }) { onMove(m.name) }
        Line()
    }
}
/** İşaret ile yüzde satır sonunda ayrılmasın diye aralarında görünmez birleştirici var. */
private fun percent(v: Double) = signed(v).let { s -> val n = s.trimStart('+', '−'); s.dropLast(n.length) + "\u2060" + tx("%{0}", n) }
/** Vücut kilosu ile gücün birlikte ne söylediği. Tahmindir, kesin konuşmaz. */
private fun bodyNote(kg: Double, power: Double): String? = when {
    kg >= .3 && power >= .5 -> tx("Kilon da gücün de artmış. Aldığın kilonun bir kısmı muhtemelen kas.")
    kg >= .3 -> tx("Kilon artmış ama gücün artmamış. Aldığın kilonun çoğu kas olmayabilir.")
    kg <= -.3 && power >= -.5 -> tx("Kilo verirken gücünü korumuşsun. Kasını da koruyor olman muhtemel.")
    kg <= -.3 -> tx("Kilon da gücün de azalmış. Kas da kaybediyor olabilirsin.")
    power >= .5 -> tx("Kilon aynı kalmış, gücün artmış. Yavaş yavaş kas kazanıyor olabilirsin.")
    else -> null
}

/** Dönem dönem kilo farkı. Sonuncusu şimdiki dönemdir. */
@Composable
private fun Bars(all: List<Pair<String, Double>>) {
    val p = pal; val tm = rememberTextMeasurer(); val lab = Type.label.copy(color = p.muted); val now = Type.label.copy(color = p.ink)
    Canvas(Modifier.fillMaxWidth().padding(top = 24.dp).height(160.dp).semantics { contentDescription = all.joinToString(", ") { (d, v) -> "$d ${signed(v)} kg" } }) {
        val top = 20.dp.toPx(); val bottom = size.height - 24.dp.toPx(); val under = if (all.any { it.second < 0 }) 20.dp.toPx() else 0f
        val hi = maxOf(0.0, all.maxOf { it.second }); val lo = minOf(0.0, all.minOf { it.second }); val k = (bottom - under - top) / (hi - lo).coerceAtLeast(1.0).toFloat()
        val zero = top + hi.toFloat() * k; val each = size.width / all.size; val w = minOf(40.dp.toPx(), each * .7f)
        all.forEachIndexed { i, (d, v) ->
            val x = each * (i + .5f); val last = i == all.lastIndex; val h = v.toFloat() * k; val s = if (last) now else lab
            val y = if (v < 0) zero else zero - h
            drawRoundRect(if (last) p.ink else p.raised, Offset(x - w / 2, y), Size(w, abs(h).coerceAtLeast(2.dp.toPx())), CornerRadius(4.dp.toPx()))
            val a = tm.measure(signed(v), s); drawText(a, topLeft = Offset(x - a.size.width / 2, if (v < 0) zero - h + 2.dp.toPx() else y - a.size.height - 2.dp.toPx()))
            val b = tm.measure(d, s); drawText(b, topLeft = Offset(x - b.size.width / 2, size.height - b.size.height))
        }
    }
}

@Composable
private fun Ranges(v: Int, on: (Int) -> Unit) = Segments(modifier = Modifier.padding(top = 16.dp), options = listOf(30 to tx("1 ay"), 90 to tx("3 ay"), 365 to tx("1 yıl"), 36500 to tx("Hepsi")), selected = v, onSelect = on)

/** Tek çizgi. Parmağını gezdirince okunan değer üstte yazar. */
@Composable
private fun Chart(pts: List<Pt>, unit: String, goal: Double?, color: PlateColor) {
    val p = pal; val tm = rememberTextMeasurer(); val lab = Type.label.copy(color = p.muted)
    var sel by remember(pts.size, pts.first().day, unit) { mutableStateOf<Int?>(null) }
    val line = if (color == PlateColor.BLACK) p.ink else color.ink.main
    val vals = pts.map { it.v } + listOfNotNull(goal)
    val span = vals.max() - vals.min()
    val st = listOf(.5, 1.0, 2.0, 2.5, 5.0, 10.0, 20.0, 25.0, 50.0, 100.0).firstOrNull { span / it <= 3.5 } ?: 200.0
    val lo = (floor((vals.min() - st * .15) / st) * st).coerceAtLeast(0.0); val hi = ceil((vals.max() + st * .15) / st) * st
    val s = sel?.let { pts.getOrNull(it) }
    Text(if (s != null) "${longDate(s.day)}: ${num(s.v)} $unit${s.note}" else "", Modifier.padding(top = 16.dp).heightIn(min = 20.dp), style = Type.meta)
    val days = pts.map { daysBetween(pts.first().day, it.day).toFloat() }
    val total = days.last().coerceAtLeast(1f)
    fun nearest(x: Float, l: Float, w: Float) = days.indices.minBy { abs(l + days[it] / total * w - x) }
    Canvas(Modifier.fillMaxWidth().height(216.dp).semantics { contentDescription = tx("{0} kayıt. {1} {2} ile başlıyor, {3} {2} ile bitiyor.", pts.size, num(pts.first().v), unit, num(pts.last().v)) }
        .pointerInput(pts.size, unit) { detectTapGestures { o -> sel = nearest(o.x, 36.dp.toPx(), size.width - 48.dp.toPx()) } }
        .pointerInput(pts.size, unit) { detectHorizontalDragGestures { c, _ -> val i = nearest(c.position.x, 36.dp.toPx(), size.width - 48.dp.toPx()); if (i != sel) { sel = i; Fx.step() } } }) {
        val l = 36.dp.toPx(); val r = size.width - 12.dp.toPx(); val t = 10.dp.toPx(); val b = size.height - 28.dp.toPx()
        fun y(v: Double) = (t + (hi - v) / (hi - lo) * (b - t)).toFloat()
        fun x(i: Int) = if (pts.size == 1) (l + r) / 2 else l + days[i] / total * (r - l)
        var g = lo
        while (g <= hi + .001) {
            drawLine(p.line, Offset(l, y(g)), Offset(size.width, y(g)), 1.dp.toPx())
            val m = tm.measure(num(g), lab); drawText(m, topLeft = Offset(0f, y(g) - m.size.height / 2)); g += st
        }
        if (goal != null) {
            drawLine(p.muted, Offset(l, y(goal)), Offset(size.width, y(goal)), 1.5.dp.toPx(), pathEffect = PathEffect.dashPathEffect(floatArrayOf(4.dp.toPx(), 5.dp.toPx())))
            drawText(tm.measure(tx("Hedef"), lab), topLeft = Offset(l + 4.dp.toPx(), y(goal) - 20.dp.toPx()))
        }
        val path = Path(); pts.indices.forEach { i -> if (i == 0) path.moveTo(x(i), y(pts[i].v)) else path.lineTo(x(i), y(pts[i].v)) }
        drawPath(path, line, style = Stroke(2.5.dp.toPx(), cap = StrokeCap.Round, join = StrokeJoin.Round))
        val i = sel?.coerceAtMost(pts.lastIndex) ?: pts.lastIndex; val c = Offset(x(i), y(pts[i].v))
        if (sel != null) drawLine(p.muted, Offset(c.x, t), Offset(c.x, b), 1.dp.toPx())
        drawCircle(p.bg, 8.dp.toPx(), c); drawCircle(line, 5.5.dp.toPx(), c)
        if (pts.size > 1) drawText(tm.measure(shortDate(pts.first().day), lab), topLeft = Offset(l, b + 10.dp.toPx()))
        val e = tm.measure(shortDate(pts.last().day), lab); drawText(e, topLeft = Offset(if (pts.size == 1) (l + r) / 2 - e.size.width / 2 else size.width - e.size.width, b + 10.dp.toPx()))
    }
}
