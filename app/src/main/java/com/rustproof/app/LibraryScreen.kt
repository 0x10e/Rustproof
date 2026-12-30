package com.rustproof.app

import android.graphics.BitmapFactory
import android.provider.Settings.Global
import android.util.LruCache
import androidx.compose.animation.core.animate
import androidx.compose.animation.core.tween
import androidx.compose.animation.core.withInfiniteAnimationFrameMillis
import androidx.compose.foundation.*
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.Slider
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawWithContent
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.input.pointer.positionChange
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import kotlin.math.*

/* ---------- canlandırma ---------- */

object Figure {
    /** Testlerde GL yok: doluysa canlandırma yerine hazır resim görünür. */
    var frozen: Float? = null
}

private fun ease(t: Float) = if (t < .5f) 2 * t * t else 1 - 2 * (1 - t) * (1 - t)
/** Tekrar: kaldır, tut, daha yavaş geri dön, bekle. Esnemede bekleme uzun. */
fun phase(kind: Int, loop: Int, ms: Long): Float {
    if (kind == 2) return 0f
    if (kind == 1) return (ms % loop) / loop.toFloat()
    val (go, hold, back, rest) = if (kind == 3) listOf(1600L, 2600L, 1300L, 600L) else listOf(1150L, 250L, 1350L, 400L)
    var t = ms % (go + hold + back + rest)
    if (t < go) return ease(t / go.toFloat())
    t -= go; if (t < hold) return 1f
    t -= hold; return if (t < back) 1 - ease(t / back.toFloat()) else 0f
}

/** Bir turun süresi: kaydırma çubuğu bu kadarını gösterir. */
fun cycle(kind: Int, loop: Int): Long = when (kind) { 1 -> loop.toLong(); 3 -> 6100L; else -> 3150L }

/** Küçük resimler, tools/karakter/kucuk.py üretir: a açık, k koyu tema. */
private object Thumbs {
    private val kept = LruCache<String, ImageBitmap>(120)
    fun peek(key: String): ImageBitmap? = kept[key]
    fun load(key: String): ImageBitmap? = runCatching { App.ctx.assets.open("kucuk/$key.webp").use { BitmapFactory.decodeStream(it) }.asImageBitmap() }.getOrNull()?.also { kept.put(key, it) }
}

@Composable
internal fun Thumb(i: Int, modifier: Modifier = Modifier.size(56.dp)) {
    val name = (if (pal.dark) "k" else "a") + i
    val img by key(name) { produceState(Thumbs.peek(name) ?: if (Figure.frozen != null) Thumbs.load(name) else null) { if (value == null) value = withContext(Dispatchers.IO) { Thumbs.load(name) } } }
    Box(modifier) { img?.let { Image(it, null, Modifier.fillMaxSize()) } }
}

/** Hazır bakış açıları. Yön, çizicinin yaw açısı: -90 yüzüne, 0 yanına, 90 sırtına bakar. null: hareketin kendi açısı. */
private enum class View(private val tr: String, val yaw: Float?) { START("İlk açı", null), FRONT("Önden", -90f), SIDE("Yandan", 0f), BACK("Arkadan", 90f); val label get() = tx(tr) }

/** Hareketi oynatır: dokununca durur, sürükleyince döner. Altında ilerletme çubuğu ve bakış açıları durur. */
@Composable
private fun Player(i: Int, name: String) {
    val p = pal; val ctx = LocalContext.current; val base = remember(i) { Body.head(i) }
    val still = Stage.broken || Figure.frozen != null; val scope = rememberCoroutineScope(); val span = cycle(base.kind, base.ms)
    // Telefonda animasyonlar kapalıysa duruk başlar, dokununca oynar.
    var on by rememberSaveable { mutableStateOf(Global.getFloat(ctx.contentResolver, Global.ANIMATOR_DURATION_SCALE, 1f) != 0f) }
    var slow by rememberSaveable { mutableStateOf(false) }
    var ms by rememberSaveable { mutableFloatStateOf(0f) }
    var turn by rememberSaveable { mutableFloatStateOf(0f) }; var tilt by rememberSaveable { mutableFloatStateOf(0f) }
    var view by rememberSaveable { mutableStateOf<View?>(View.START) }; var swing by remember { mutableStateOf<Job?>(null) }
    LaunchedEffect(on, slow) { if (on) { var last = -1L; while (true) withInfiniteAnimationFrameMillis { t -> if (last >= 0) ms = (ms + (t - last) * (if (slow) .4f else 1f)) % span; last = t } } }
    /** Seçilen açıya kısa yoldan döner. */
    fun face(v: View) {
        view = v; swing?.cancel(); val a = turn; val b = tilt
        val d = (((v.yaw ?: base.yaw) - base.yaw - a) % 360 + 540) % 360 - 180; val e = if (v.yaw == null) 0f else 8f - base.pitch
        swing = scope.launch { animate(0f, 1f, animationSpec = tween(420)) { k, _ -> turn = a + d * k; tilt = b + (e - b) * k } }
    }
    Box(Modifier.fillMaxWidth().padding(top = 8.dp).clip(RoundedCornerShape(12.dp)).clickable(enabled = base.kind != 2, role = Role.Button, onClickLabel = if (on) tx("Durdur") else tx("Oynat")) { on = !on }
        .then(if (still) Modifier else Modifier.spin { d -> swing?.cancel(); view = null; turn -= d.x * .6f; tilt = (base.pitch + tilt + d.y * .4f).coerceIn(0f, 82f) - base.pitch })
        .semantics { contentDescription = tx("{0} hareketinin canlandırması", name) }) {
        val size = Modifier.fillMaxWidth().height(336.dp)
        if (still) Box(size, Alignment.Center) { Thumb(i, Modifier.size(288.dp)) }
        else AndroidView(::BodyView, size.fade(p.bg)) { it.shot = Shot(i, phase(base.kind, base.ms, ms.toLong()), p.dark, base.yaw + turn, base.pitch + tilt) }
    }
    if (base.kind != 2 && !Stage.broken) Row(Modifier.fillMaxWidth().offset(x = (-12).dp).padding(top = 8.dp), verticalAlignment = Alignment.CenterVertically) {
        IconBtn(if (on) Icons.pause else Icons.play, if (on) tx("Durdur") else tx("Oynat")) { on = !on }
        Scrub({ ms / span }, Modifier.weight(1f)) { on = false; ms = it * (span - 1) }
        Box(Modifier.padding(start = 8.dp).offset(x = 12.dp).heightIn(min = 44.dp).clip(RoundedCornerShape(12.dp)).background(if (slow) p.ink else p.surface).toggleable(slow, role = Role.Switch) { slow = it; on = true }.padding(horizontal = 16.dp), Alignment.Center) {
            Text(tx("Yavaş"), style = Type.item.copy(fontSize = Type.meta.fontSize), color = if (slow) p.bg else p.ink)
        }
    }
    if (!Stage.broken) Segments(View.entries.map { it to it.label }, view, Modifier.padding(top = 8.dp)) { face(it) }
    Text(if (Stage.broken) tx("Bu telefon canlandırmayı çizemiyor, hazır resmi görüyorsun.") else tx("Parmağını üstünde kaydırarak da çevirebilirsin."), Modifier.fillMaxWidth().padding(vertical = 16.dp), style = Type.meta, color = p.muted, textAlign = TextAlign.Center)
}

/** Kareye sığmayan yüksek makine kenarda kesilmiş durmasın, zemine karışsın. */
private fun Modifier.fade(c: Color) = drawWithContent {
    drawContent(); val z = c.copy(alpha = 0f)
    drawRect(Brush.horizontalGradient(0f to c, .03f to z, .97f to z, 1f to c)); drawRect(Brush.verticalGradient(0f to c, .04f to z))
}

/** Hareketi elle ileri geri sardıran çubuk. */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun Scrub(at: () -> Float, modifier: Modifier, onMove: (Float) -> Unit) {
    val p = pal
    Slider(at(), onMove, modifier.semantics { contentDescription = tx("Hareketin neresinde") },
        thumb = { Box(Modifier.size(20.dp).clip(CircleShape).background(p.ink)) },
        track = { s -> Box(Modifier.fillMaxWidth().height(4.dp).clip(CircleShape).background(p.raised)) { Box(Modifier.fillMaxWidth(s.value).fillMaxHeight().background(p.ink)) } })
}

/** Yana sürükleme ya da basılı tutup çekme döndürür. Dikey başlayan hareket sayfayı kaydırmaya devam eder. Açı, dp cinsinden kaymadan gelir. */
private fun Modifier.spin(onTurn: (Offset) -> Unit) = pointerInput(Unit) {
    awaitEachGesture {
        val id = awaitFirstDown(requireUnconsumed = false).id; var sum = Offset.Zero; var mine = false
        // null: süre doldu, parmak yerinde duruyor. false: parmak kalktı ya da sayfa kayıyor.
        val go = withTimeoutOrNull(viewConfiguration.longPressTimeoutMillis) {
            while (true) {
                val c = awaitPointerEvent().changes.firstOrNull { it.id == id }; if (c == null || !c.pressed || c.isConsumed) return@withTimeoutOrNull false
                sum += c.positionChange()
                if (sum.getDistance() > viewConfiguration.touchSlop) { mine = abs(sum.x) > abs(sum.y); if (mine) c.consume(); return@withTimeoutOrNull mine }
            }
            @Suppress("UNREACHABLE_CODE") false
        }
        if (go == false) return@awaitEachGesture
        while (true) {
            val c = awaitPointerEvent().changes.firstOrNull { it.id == id } ?: break; val d = c.positionChange()
            // Basılı tutup hiç çekmeden bırakmak dokunmadır; çekildiyse bırakış dokunma sayılmasın.
            if (!c.pressed) { if (mine) c.consume(); break }
            if (d != Offset.Zero) { mine = true; c.consume(); onTurn(Offset(d.x.toDp().value, d.y.toDp().value)) }
        }
    }
}

/* ---------- ekranlar ---------- */

@Composable
fun MovesScreen() = Column(Modifier.fillMaxSize()) {
    Box(Modifier.padding(horizontal = 24.dp)) { Header(tx("Hareketler")) { Nav.open(Page.Settings) } }
    MoveList(Modifier.weight(1f))
}

/** Hareketler işaretlenerek seçilir, liste kapanmaz. */
@Composable
fun PickScreen(w: Int, own: Boolean = false) = Column(Modifier.fillMaxSize().systemBarsPadding().imePadding()) {
    val day = Store.state.plan(own)[w]; val start = rememberSaveable { day?.exercises.orEmpty().map { it.id } }
    // Yanlışlıkla çıkarılıp geri seçilen hareket, ayarlanmış set ve kilosuyla döner.
    val before = remember { day?.exercises.orEmpty() }
    PageBar(tx("Hareket seç"), { Nav.back() })
    MoveList(Modifier.weight(1f), w, own) { toggleMove(w, it, own, before) }
    val n = day?.exercises?.size ?: 0
    Btn(if (n == 0) tx("Tamam") else tx("Tamam, {0} hareket", n), { Nav.fresh = day!!.exercises.map { it.id }.filter { it !in start }.singleOrNull(); Nav.back() }, Modifier.fillMaxWidth().padding(horizontal = 24.dp).padding(top = 8.dp, bottom = 16.dp), enabled = n > 0)
}

private fun AppState.has(w: Int, name: String, own: Boolean) = plan(own)[w]?.exercises.orEmpty().any { it.name == name }
private fun AppState.toggled(w: Int, name: String, own: Boolean, before: List<Exercise> = emptyList()): AppState {
    val p = plan(own); val d = p[w] ?: blank(p)
    val ex = if (has(w, name, own)) d.exercises.filter { it.name != name } else d.exercises + before.filter { it.name == name }.ifEmpty { listOf(Library.starter(name, best[name])) }
    // Adını elle koymadıysan gün, çalışan kasların adını alır.
    val auto = d.name == NEW_DAY || d.name == PlanText.name(d.exercises)
    return withPlan(own, p + (w to d.copy(name = if (auto) PlanText.name(ex) ?: NEW_DAY else d.name, exercises = ex)))
}
private fun toggleMove(w: Int, name: String, own: Boolean, before: List<Exercise>) { Fx.step(); Store.update { it.toggled(w, name, own, before) } }
/** Kütüphaneden bir güne ekler. Gün dinlenme günüyse yeni bir antrenman açar. */
private fun addMove(w: Int, name: String) = if (Store.state.has(w, name, false)) Nav.say(tx("{0} gününde zaten var.", dayName(w))) else Nav.change(tx("{0} gününe eklendi.", dayName(w))) { it.toggled(w, name, false) }

@Composable
private fun MoveList(modifier: Modifier = Modifier, w: Int? = null, draft: Boolean = false, onPick: (String) -> Unit = {}) = Column(modifier) {
    var q by rememberSaveable { mutableStateOf("") }
    var muscle by rememberSaveable { mutableStateOf<String?>(null) }
    var gear by rememberSaveable { mutableStateOf<String?>(null) }
    var sheet by remember { mutableStateOf<String?>(null) }
    val list = rememberLazyListState()
    val hits = remember(q, muscle, gear) { Library.search(q, muscle, gear) }
    // Arama ya da süzgeç değişince başa dön; geri gelindiğinde yerinde kal.
    val filter = "$q|$muscle|$gear"; var shown by rememberSaveable { mutableStateOf(filter) }
    LaunchedEffect(filter) { if (shown != filter) { shown = filter; list.scrollToItem(0) } }
    Column(Modifier.padding(horizontal = 24.dp).padding(bottom = 8.dp), Arrangement.spacedBy(8.dp)) {
        Field(q, tx("{0} hareket içinde ara", Library.all.size)) { q = it }
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Filter(muscle?.let { Library.muscles[it] } ?: tx("Bütün kaslar"), Modifier.weight(1f)) { sheet = "kas" }
            Filter(gear?.let { tx(it) } ?: tx("Bütün ekipman"), Modifier.weight(1f)) { sheet = "ekipman" }
        }
    }
    val flat = q.isNotBlank() || muscle != null
    val chosen = if (w == null) emptySet() else Store.state.plan(draft)[w]?.exercises.orEmpty().map { it.name }.toSet()
    val own = if (w == null || q.isBlank()) emptyList() else (Store.state.best.keys + chosen).filter { Library.indexOf(it) < 0 && Library.fold(q) in Library.fold(it) }
    // Başlıklar ve hareketler tek listede: eksi sayı kas grubunun sırası.
    val rows = remember(hits, flat) { if (flat) hits else Library.muscles.keys.withIndex().flatMap { (n, k) -> val g = hits.filter { Library.all[it].k == k }; if (g.isEmpty()) g else listOf(-1 - n) + g } }
    LazyColumn(Modifier.fillMaxSize(), list, PaddingValues(start = 24.dp, end = 24.dp, bottom = 24.dp)) {
        if (w != null) {
            itemsIndexed(own) { _, n -> ListRow(n, tx("Kendi hareketin"), trail = { Icon(if (n in chosen) Icons.check else Icons.plus, if (n in chosen) tx("Seçili") else null, Modifier.size(20.dp), tint = if (n in chosen) pal.ink else pal.muted) }) { onPick(n) }; Line() }
            val t = q.trim()
            if (t.isNotEmpty() && Library.indexOf(t) < 0 && !(Lang.en && Library.all.any { it.e.equals(t, true) }) && own.none { it.equals(t, true) }) item { ListRow(tx("\"{0}\" ekle", t), tx("Kendi hareketin olarak"), trail = { Icon(Icons.plus, null, Modifier.size(20.dp), tint = pal.muted) }) { onPick(t) }; Line() }
        }
        if (hits.isEmpty()) item { Text(tx("Eşleşen hareket yok. Başka bir kelime dene ya da filtreyi kaldır."), Modifier.padding(vertical = 24.dp), style = Type.meta, color = pal.muted) }
        itemsIndexed(rows, key = { _, r -> r }, contentType = { _, r -> r < 0 }) { n, r ->
            if (r < 0) Text(Library.muscles.values.elementAt(-1 - r), Modifier.padding(top = if (n == 0) 24.dp else 32.dp, bottom = 8.dp).semantics { heading() }, style = Type.head)
            else {
                val m = Library.all[r]
                Row(Modifier.fillMaxWidth().clickable(role = Role.Button) { Nav.open(Page.Info(r, w ?: 0, draft)) }.heightIn(min = 72.dp).padding(vertical = 8.dp), Arrangement.spacedBy(16.dp), Alignment.CenterVertically) {
                    Thumb(r)
                    Column(Modifier.weight(1f)) {
                        Text(m.title, style = Type.item)
                        Text(if (muscle != null || (q.isBlank() && gear == null)) tx(m.q) else "${Library.muscles[m.k]}, ${lower(tx(m.q))}", style = Type.meta, color = pal.muted)
                    }
                    if (w == null) Icon(Icons.chevron, null, Modifier.size(20.dp), tint = pal.muted)
                    else Tick(m.a in chosen, m.title) { onPick(m.a) }
                }
                if (n < rows.lastIndex && rows[n + 1] >= 0) Line()
            }
        }
    }
    when (sheet) {
        "kas" -> Choice(tx("Kas grubu"), Library.muscles.map { (k, l) -> Triple(k, l, Library.all.count { it.k == k }) }, muscle, { sheet = null }) { muscle = it }
        "ekipman" -> Choice(tx("Ekipman"), Library.gear.map { g -> Triple(g, tx(g), Library.all.count { it.q == g }) }, gear, { sheet = null }) { gear = it }
    }
}

/** 48 dp dokunma alanı içinde yuvarlak seçim kutusu. */
@Composable
private fun Tick(on: Boolean, name: String, onClick: () -> Unit) = Box(Modifier.offset(x = 8.dp).size(48.dp).clip(CircleShape).toggleable(on, role = Role.Checkbox) { onClick() }.semantics { contentDescription = if (on) tx("{0} çıkar", name) else tx("{0} ekle", name) }, Alignment.Center) {
    Box(Modifier.size(32.dp).clip(CircleShape).background(if (on) pal.ink else pal.surface), Alignment.Center) { Icon(if (on) Icons.check else Icons.plus, null, Modifier.size(20.dp), tint = if (on) pal.bg else pal.ink) }
}

@Composable
private fun Filter(text: String, modifier: Modifier, onClick: () -> Unit) = Row(modifier.clip(RoundedCornerShape(12.dp)).background(pal.surface).clickable(role = Role.Button, onClickLabel = tx("Seç"), onClick = onClick).heightIn(min = 48.dp).padding(start = 16.dp, end = 12.dp), verticalAlignment = Alignment.CenterVertically) {
    Text(text, Modifier.weight(1f), style = Type.item.copy(fontSize = Type.meta.fontSize), maxLines = 1, overflow = TextOverflow.Ellipsis)
    Icon(Icons.down, null, Modifier.size(20.dp), tint = pal.muted)
}

@Composable
private fun Choice(title: String, options: List<Triple<String, String, Int>>, selected: String?, onClose: () -> Unit, onPick: (String?) -> Unit) = Sheet(onClose) {
    Text(title, Modifier.padding(bottom = 8.dp), style = Type.head)
    LazyColumn(Modifier.weight(1f, false)) {
        itemsIndexed(listOf<Triple<String?, String, Int>>(Triple(null, tx("Hepsi"), Library.all.size)) + options) { i, (k, l, n) ->
            if (i > 0) Line()
            ListRow(l, tx("{0} hareket", n), trail = { if (k == selected) Icon(Icons.check, tx("Seçili"), Modifier.size(20.dp)) }) { onPick(k); onClose() }
        }
    }
}

@Composable
fun InfoScreen(i: Int, w: Int, own: Boolean = false) {
    val m = Library.all.getOrNull(i) ?: run { LaunchedEffect(Unit) { Nav.back() }; return }
    var days by remember { mutableStateOf(false) }
    Column(Modifier.fillMaxSize().systemBarsPadding()) {
        PageBar(m.title, { Nav.back() })
        Column(Modifier.weight(1f).verticalScroll(rememberScrollState()).padding(horizontal = 24.dp).padding(bottom = 24.dp)) {
            Player(i, m.title)
            Text(Library.muscles[m.k].orEmpty(), style = Type.item)
            val help = m.y.joinToString(", ") { lower(Library.muscles[it].orEmpty()) }
            Text((if (help.isEmpty()) "" else (if (m.k in setOf("tum", "kardiyo", "esneme")) "" else tx("Yardımcı: ")) + help + ". ").replaceFirstChar { it.titlecase(Lang.locale) } + tx(m.q), style = Type.meta, color = pal.muted)
            if (!Lang.en) Text(m.e, style = Type.meta, color = pal.muted)
            Section(tx("Nasıl yapılır"))
            m.steps.forEachIndexed { n, t ->
                Row(Modifier.fillMaxWidth().padding(vertical = 8.dp), Arrangement.spacedBy(16.dp)) {
                    Text("${n + 1}", Modifier.width(16.dp), style = Type.item, color = pal.muted)
                    Text(t, Modifier.weight(1f), style = Type.body)
                }
            }
            Column(Modifier.padding(top = 16.dp).fillMaxWidth().clip(RoundedCornerShape(12.dp)).background(pal.surface).padding(16.dp)) {
                Text(tx("Dikkat"), style = Type.item); Text(m.care, Modifier.padding(top = 4.dp), style = Type.body)
            }
            Store.state.best[m.a]?.let { b -> Section(tx("Rekorun")); ListRow(load(b.kg, b.reps, m.a), longDate(b.at)) }
        }
        val on = w > 0 && Store.state.has(w, m.a, own)
        Btn(if (on) tx("Günden çıkar") else if (w > 0) tx("{0} gününe ekle", dayName(w)) else tx("Programa ekle"), { if (w > 0) { toggleMove(w, m.a, own, emptyList()); Nav.back() } else days = true }, Modifier.fillMaxWidth().padding(horizontal = 24.dp, vertical = 16.dp))
    }
    if (days) Sheet({ days = false }) {
        Text(tx("Hangi güne?"), Modifier.padding(bottom = 8.dp), style = Type.head)
        Column(Modifier.weight(1f, false).verticalScroll(rememberScrollState())) {
            for (d in 1..7) {
                if (d > 1) Line()
                ListRow(dayName(d), Store.state.program[d]?.title ?: tx("Dinlenme günü"), trail = { Icon(Icons.plus, null, Modifier.size(20.dp), tint = pal.muted) }) { days = false; addMove(d, m.a) }
            }
        }
    }
}
