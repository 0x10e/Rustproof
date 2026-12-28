package com.rustproof.app

import androidx.compose.animation.*
import androidx.compose.animation.core.*
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.delay

@Composable
fun WorkoutScreen() {
    val st = Store.state; val day = st.active ?: Store.today
    val plan = st.planOn(day); val sets = st.sets(day)
    val valid = plan != null && sets.isNotEmpty() && (st.active != null || st.openOn(day))
    // Telafi edilen günün hareketleri programdan silinmiş olabilir; takılı kalma, bugüne dön.
    LaunchedEffect(valid) { if (!valid) Store.update { it.startToday() }; if (!valid && Nav.stack.lastOrNull() == Page.Workout) Nav.back() }
    if (!valid) return
    val view = LocalView.current
    DisposableEffect(Unit) { view.keepScreenOn = true; onDispose { view.keepScreenOn = false } }

    var picked by remember { mutableStateOf<String?>(null) }
    var record by remember { mutableStateOf(false) }
    var queue by remember { mutableStateOf(false) }
    var edit by remember { mutableStateOf<String?>(null) }
    val cur = sets.firstOrNull { it.key == picked && !it.done } ?: sets.firstOrNull { !it.done }
    val done = sets.count { it.done }

    fun complete() {
        val c = cur ?: return
        val pr = st.isRecord(day, c)
        val left = sets.size - done - 1
        val len = st.settings.restSeconds * 1000L
        Store.update { it.tick(day, c).copy(rest = if (left > 0 && len > 0) Rest(System.currentTimeMillis() + len, len) else null) }
        record = pr; picked = null
        if (st.active == null) Reminders.started(App.ctx)
        if (pr) Fx.record() else Fx.tick(c.index)
    }
    fun finish() {
        val before = Store.state.copy(rest = null); val s = before.settings; val today = Store.today
        val cleaned = before.history[day]?.status == Status.MISSED
        Store.update {
            val f = it.finish(day)
            if (s.proteinOn && f.supplements[today]?.protein != true) f.copy(snooze = f.snooze + ("PROTEIN" to System.currentTimeMillis() + s.proteinAfter * 60_000L)) else f
        }
        if (cleaned) Reminders.cancel(App.ctx, Kind.RUST) else Reminders.started(App.ctx)
        Nav.back(); Nav.open(Page.Finish(day, before, cleaned))
    }

    Column(Modifier.fillMaxSize().systemBarsPadding()) {
        Row(Modifier.fillMaxWidth().height(64.dp).padding(horizontal = 12.dp), verticalAlignment = Alignment.CenterVertically) {
            IconBtn(Icons.close, "Antrenmandan çık") { Nav.back() }
            Column(Modifier.weight(1f).padding(horizontal = 4.dp)) {
                Text(plan!!.name, style = Type.item, maxLines = 1, overflow = TextOverflow.Ellipsis)
                Elapsed(st.sessions[day]?.startedAt ?: 0L, st.active != null)
            }
            if (st.active != null) TextBtn("Vazgeç", color = pal.muted) { Store.update { it.copy(active = null, rest = null) }; Nav.back() }
            else if (done > 0 && cur != null) TextBtn("Bitir", color = pal.muted) { finish() }
        }
        Column(Modifier.weight(1f).fillMaxWidth().verticalScroll(rememberScrollState()).padding(horizontal = 24.dp), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.SpaceEvenly) {
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                val info = cur?.let { Library.indexOf(it.ex.name) } ?: -1
                Row(if (info < 0) Modifier else Modifier.clip(RoundedCornerShape(12.dp)).clickable(role = Role.Button, onClickLabel = "Nasıl yapılır") { Nav.open(Page.Info(info)) }.heightIn(min = 48.dp).padding(horizontal = 8.dp), Arrangement.spacedBy(8.dp), Alignment.CenterVertically) {
                    Text(cur?.ex?.name ?: "Bütün setler tamam", Modifier.weight(1f, false), style = Type.title, textAlign = TextAlign.Center)
                    if (info >= 0) Icon(Icons.info, null, Modifier.size(20.dp), tint = pal.muted)
                }
                val prev = cur?.let { c -> st.lifts[c.ex.name]?.filterKeys { it < day }?.maxByOrNull { it.key }?.value }
                Text(if (cur == null) "Plakan hazır." else if (prev != null) "Geçen sefer ${load(prev.kg, prev.reps, cur!!.ex.name)}" else "İlk kaydın olacak", Modifier.padding(top = 4.dp), style = Type.body, color = pal.muted)
            }
            Box(Modifier.padding(vertical = 8.dp), contentAlignment = Alignment.Center) {
                PlateProgress(sets, plan!!.color, 228.dp, numberSize = 56)
            }
            Row(Modifier.clip(RoundedCornerShape(12.dp)).background(pal.surface).clickable(role = Role.Button) { queue = true }.heightIn(min = 48.dp).padding(start = 16.dp, end = 16.dp), verticalAlignment = Alignment.CenterVertically) {
                val ids = sets.map { it.ex.id }.distinct()
                val at = cur?.let { ids.indexOf(it.ex.id) } ?: ids.lastIndex
                val nextEx = sets.firstOrNull { !it.done && it.ex.id != cur?.ex?.id }
                Text(if (nextEx != null) "Hareket ${at + 1}/${ids.size}, sonra ${nextEx.ex.name}" else "Hareket ${at + 1}/${ids.size}", Modifier.weight(1f, false), style = Type.meta, maxLines = 1, overflow = TextOverflow.Ellipsis)
                Icon(Icons.down, "Bütün setleri göster", Modifier.padding(start = 8.dp).size(20.dp), tint = pal.muted)
            }
        }
        Column(Modifier.fillMaxWidth().padding(horizontal = 24.dp, vertical = 16.dp)) {
            Strip(st.rest, cur, sets, record) { record = false }
            if (cur != null) {
                Row(Modifier.padding(vertical = 8.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Stepper(num(cur.kg), "kg", Modifier.weight(1f), { edit = "kg" }) { d -> step(day, cur.key) { s -> s.copy(kg = (s.kg + 2.5 * d).coerceAtLeast(0.0)) } }
                    val unit = Library.unit(cur.ex.name); val by = if (unit == "sn") 5 else 1
                    Stepper("${cur.reps}", unit, Modifier.weight(1f), { edit = "reps" }) { d -> step(day, cur.key) { s -> s.copy(reps = (s.reps + by * d).coerceAtLeast(1)) } }
                }
                Btn("Seti tamamla", ::complete, Modifier.fillMaxWidth(), icon = Icons.check, height = 64.dp)
            } else {
                Spacer(Modifier.height(8.dp))
                Btn("Antrenmanı bitir", ::finish, Modifier.fillMaxWidth(), height = 64.dp)
            }
        }
    }
    if (queue) Sheet({ queue = false }) {
        Text("Setler", style = Type.head)
        Text("Bir sete dokun: tamamsa geri alınır, değilse sıraya geçer.", Modifier.padding(bottom = 8.dp), style = Type.meta, color = pal.muted)
        Column(Modifier.weight(1f, false).verticalScroll(rememberScrollState())) {
            for (g in sets.groupBy { it.ex.id }.values) {
                Text(g.first().ex.name, Modifier.padding(top = 16.dp, bottom = 8.dp), style = Type.item)
                for (line in g.chunked(3)) Row(Modifier.fillMaxWidth().padding(bottom = 8.dp), Arrangement.spacedBy(8.dp)) {
                    for (s in line) {
                        val ink = plan!!.color.ink
                        Box(Modifier.weight(1f).heightIn(min = 48.dp).clip(RoundedCornerShape(12.dp)).background(if (s.done) ink.main else pal.surface).then(if (s.key == cur?.key) Modifier.border(2.dp, pal.ink, RoundedCornerShape(12.dp)) else Modifier)
                            .clickable(role = Role.Button) {
                                if (s.done) { Store.update { it.untick(day, s).copy(rest = null) }; Fx.undo() } else { picked = s.key; queue = false }
                            }.padding(horizontal = 4.dp), Alignment.Center) { Text(load(s.kg, s.reps, s.ex.name) + if (s.pr) "\nrekor" else "", textAlign = TextAlign.Center, style = Type.item.copy(fontSize = Type.meta.fontSize), color = if (s.done) ink.text else pal.ink) }
                    }
                    repeat(3 - line.size) { Spacer(Modifier.weight(1f)) }
                }
            }
        }
    }
    if (cur != null && edit == "kg") NumberSheet(cur.ex.name, cur.kg, "kg", true, bar = usesBar(cur.ex.name), onClose = { edit = null }) { v -> Store.update { it.adjust(day, cur, kg = v) } }
    if (cur != null && edit == "reps") NumberSheet(cur.ex.name, cur.reps.toDouble(), Library.unit(cur.ex.name), false, min = 1.0, onClose = { edit = null }) { v -> Store.update { it.adjust(day, cur, reps = v.toInt()) } }
}

private fun step(day: String, key: String, f: (SetItem) -> SetItem) {
    val s = Store.state.sets(day).firstOrNull { it.key == key } ?: return
    val n = f(s)
    if (n != s) { Store.update { it.adjust(day, s, n.kg, n.reps) }; Fx.step() }
}

@Composable
private fun Elapsed(start: Long, recover: Boolean) {
    var now by remember { mutableLongStateOf(System.currentTimeMillis()) }
    LaunchedEffect(Unit) { while (true) { now = System.currentTimeMillis(); delay(10_000) } }
    val m = if (start > 0) ((now - start) / 60_000).coerceAtLeast(0) else 0
    Text(listOfNotNull(if (recover) "Telafi" else null, if (start > 0) "$m dk" else if (recover) null else "Başlamaya hazır").joinToString(", "), style = Type.meta, color = pal.muted)
}

/** Düğmenin üstündeki sabit şerit: dinlenme sayacı, yeni rekor ya da kaçıncı set. Yüksekliği hiç değişmez. */
@Composable
private fun Strip(rest: Rest?, cur: SetItem?, sets: List<SetItem>, record: Boolean, clearRecord: () -> Unit) {
    var now by remember { mutableLongStateOf(System.currentTimeMillis()) }
    LaunchedEffect(rest) {
        while (rest != null) {
            now = System.currentTimeMillis()
            if (now >= rest.end) { Reminders.restFinished(App.ctx); break }
            delay(50)
        }
    }
    LaunchedEffect(record) { if (record) { delay(2600); clearRecord() } }
    Box(Modifier.fillMaxWidth().height(56.dp).clip(RoundedCornerShape(12.dp)).background(pal.surface)) {
        if (rest != null) {
            val f = ((rest.end - now).toFloat() / rest.length).coerceIn(0f, 1f)
            Box(Modifier.fillMaxHeight().fillMaxWidth(f).background(pal.raised))
        }
        Row(Modifier.fillMaxSize().padding(start = 16.dp, end = 4.dp), verticalAlignment = Alignment.CenterVertically) {
            AnimatedContent(record, Modifier.weight(1f), transitionSpec = { (scaleIn(spring(.55f, 500f), initialScale = 1.25f) + fadeIn()) togetherWith fadeOut() }, contentAlignment = Alignment.CenterStart, label = "serit") { r ->
                if (r) Text("Yeni rekor", style = Type.head)
                else if (rest != null) { val s = ((rest.end - now + 999) / 1000).coerceAtLeast(0); Text("%d:%02d".format(java.util.Locale.ROOT, s / 60, s % 60), style = Type.head) }
                else if (cur != null) Text("Set ${cur.index + 1}/${sets.count { it.ex.id == cur.ex.id }}", style = Type.item)
                else Text("Hepsi bitti", style = Type.item)
            }
            if (rest != null) {
                TextBtn("+15 sn") { Store.update { s -> s.copy(rest = s.rest?.let { Rest(it.end + 15_000, it.length + 15_000) }) }; Fx.step() }
                TextBtn("Geç") { Store.update { it.copy(rest = null) }; Fx.step() }
            }
        }
    }
}

@Composable
private fun Stepper(value: String, unit: String, modifier: Modifier, onEdit: () -> Unit, onStep: (Int) -> Unit) = Row(modifier.clip(RoundedCornerShape(12.dp)).border(1.dp, pal.raised, RoundedCornerShape(12.dp)).height(72.dp), verticalAlignment = Alignment.CenterVertically) {
    RepeatBtn(Icons.minus, "$unit azalt", Modifier.width(48.dp).fillMaxHeight()) { onStep(-1) }
    Column(Modifier.weight(1f).fillMaxHeight().clickable(role = Role.Button, onClickLabel = "Elle yaz", onClick = onEdit).semantics(true) { contentDescription = "$value $unit" }, Arrangement.Center, Alignment.CenterHorizontally) {
        Text(value, style = Type.number(26), maxLines = 1)
        Text(unit, style = Type.label, color = pal.muted)
    }
    RepeatBtn(Icons.plus, "$unit artır", Modifier.width(48.dp).fillMaxHeight()) { onStep(1) }
}

@Composable
fun FinishScreen(f: Page.Finish) {
    // Kayıt başta okunur: geri alınınca bu ekran kapanırken de çizilmeye devam ediyor.
    val r = remember { Store.state.history[f.day] } ?: return
    val drop = remember { Animatable(0f) }
    val count = remember { Animatable(0f) }
    LaunchedEffect(Unit) {
        delay(120); if (f.cleaned) Fx.cleaned() else Fx.finish()
        drop.animateTo(1f, spring(.58f, 260f))
    }
    LaunchedEffect(Unit) { delay(260); count.animateTo(1f, tween(900, easing = FastOutSlowInEasing)) }
    Column(Modifier.fillMaxSize().systemBarsPadding().padding(horizontal = 24.dp, vertical = 16.dp), horizontalAlignment = Alignment.CenterHorizontally) {
        Column(Modifier.weight(1f).verticalScroll(rememberScrollState()), Arrangement.Center, Alignment.CenterHorizontally) {
            Plate(r.status, r.color, 264.dp, Modifier.graphicsLayer {
                val v = drop.value; val s = 1.55f - .55f * v
                scaleX = s; scaleY = s; rotationZ = -70f * (1 - v); alpha = (v * 3).coerceIn(0f, 1f)
            }, r.prs > 0, r.name, f.day)
            Spacer(Modifier.height(32.dp))
            Text(if (f.cleaned) "Pas temizlendi" else "Plaka senin", style = Type.title)
            Text(if (f.cleaned) "${longDate(f.day)} artık parlıyor." else if (r.status == Status.SHORT) "Kısa antrenman da sayılır." else r.name, Modifier.padding(top = 8.dp), style = Type.body, color = pal.muted)
            Row(Modifier.fillMaxWidth().padding(top = 32.dp), Arrangement.SpaceEvenly) {
                val k = count.value
                Stat("${(r.sets * k).toInt()}", "set"); if (r.volume > 0) Stat(num((r.volume * k).toLong()), "kg"); if (r.minutes > 0) Stat("${(r.minutes * k).toInt()}", "dk"); if (r.prs > 0) Stat("${r.prs}", "rekor")
            }
        }
        Btn("Tamam", { Nav.stack.clear() }, Modifier.fillMaxWidth(), height = 56.dp)
        TextBtn("Geri al", color = pal.muted) { Store.update { f.before }; Fx.undo(); Nav.stack.clear(); Nav.open(Page.Workout) }
    }
}
@Composable private fun Stat(v: String, l: String) = Column(horizontalAlignment = Alignment.CenterHorizontally) { Text(v, style = Type.number(28)); Text(l, style = Type.meta, color = pal.muted) }
