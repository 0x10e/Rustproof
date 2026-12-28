package com.rustproof.app

import android.net.Uri
import android.util.Log
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts.*
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.core.content.FileProvider
import kotlinx.coroutines.launch
import java.io.File

private fun profile(f: (Profile) -> Profile) = Store.update { it.copy(settings = it.settings.copy(profile = f(it.settings.profile))) }
private fun show(d: Draft) { Nav.draft = d; Nav.open(Page.Preview) }

@Composable
fun StartRows() {
    ListRow("Bana göre öner", "Gününe, hedefine ve vücut ölçüne göre", trail = { Chev() }) { Nav.open(Page.Setup(null)) }; Line()
    ListRow("Türünü seç", "Tüm vücut, üst alt, itiş çekiş bacak ve diğerleri", trail = { Chev() }) { Nav.open(Page.Types) }; Line()
    ListRow("Kendim kurarım", "Günlerini ve hareketlerini tek tek seç", trail = { Chev() }) { Nav.open(Page.Own) }; Line()
    ListRow("Elimde program var", "Yaz, yapıştır ya da fotoğrafını yükle", trail = { Chev() }) { Nav.open(Page.Paste) }; Line()
}

@Composable
fun StartScreen() = Column(Modifier.fillMaxSize().systemBarsPadding()) {
    PageBar("Program oluştur", { Nav.back() })
    Column(Modifier.weight(1f).verticalScroll(rememberScrollState()).padding(horizontal = 24.dp).padding(bottom = 24.dp)) { StartRows() }
}

@Composable
fun TypesScreen() = Column(Modifier.fillMaxSize().systemBarsPadding()) {
    PageBar("Program türü", { Nav.back() })
    Column(Modifier.weight(1f).verticalScroll(rememberScrollState()).padding(horizontal = 24.dp).padding(bottom = 24.dp)) {
        for (s in Builder.data.tur) { ListRow(s.ad, s.n, dayCounts(s), trail = { Chev() }) { Nav.open(Page.Setup(s.id)) }; Line() }
    }
}
private fun dayCounts(s: Split) = s.counts.let { c -> if (c.size == 2 && c[1] == c[0] + 1) "${c[0]}-${c[1]} gün" else c.joinToString(", ") + " gün" }

@Composable
fun SetupScreen(split: String?) {
    val st = Store.state; val p = st.settings.profile; val s = split?.let { Builder.split(it) }; val cm = st.settings.heightCm; val kg = st.weightNow(Store.today)
    var sheet by remember { mutableStateOf<String?>(null) }
    // Tür seçilip gelindiyse gün sayısı ve yer o türe uydurulur.
    LaunchedEffect(split) { if (s != null) profile { q -> q.copy(days = if (q.days.size in s.gun) q.days else Builder.spread(s.counts.sortedDescending().minBy { kotlin.math.abs(it - q.days.size) }).toSet(), gear = if (q.gear.key in s.yer) q.gear else Gear.GYM) } }
    val ok = if (s != null) p.days.size in s.gun && p.gear.key in s.yer else p.days.isNotEmpty() && Builder.fits(p).isNotEmpty()
    Column(Modifier.fillMaxSize().systemBarsPadding()) {
        PageBar(s?.ad ?: "Bana göre öner", { Nav.back() })
        Column(Modifier.weight(1f).verticalScroll(rememberScrollState()).padding(horizontal = 24.dp).padding(bottom = 24.dp)) {
            Text("Hangi günler?", Modifier.padding(top = 8.dp, bottom = 8.dp), style = Type.head)
            DayPick(p.days) { d -> if (d !in p.days && p.days.size == 6) Nav.say("En az bir gün dinlen.") else profile { it.copy(days = if (d in it.days) it.days - d else it.days + d) } }
            Hint(if (s != null && p.days.size !in s.gun) "Bu tür için ${s.counts.joinToString(" ya da ")} gün seç." else if (p.days.isEmpty()) "En az bir gün seç." else "Haftada ${p.days.size} gün")
            Section("Deneyimin")
            Segments(Level.entries.map { it to it.label }, p.level) { v -> profile { it.copy(level = v) } }; Hint(p.level.note)
            Section("Hedefin")
            Segments(Goal.entries.map { it to it.label }, p.goal) { v -> profile { it.copy(goal = v) } }; Hint(p.goal.note)
            Section("Nerede çalışıyorsun?")
            Segments(Gear.entries.filter { s == null || it.key in s.yer }.map { it to it.label }, p.gear) { v -> profile { it.copy(gear = v) } }; Hint(p.gear.note)
            Section("Vücudun")
            Hint("Zorunlu değil. Başlangıç ağırlığını ve sana rahat gelecek hareketleri seçmeye yarar.")
            ListRow("Boy", value = cm?.let { "$it cm" }, trail = { Chev() }) { sheet = "cm" }; Line()
            ListRow("Kilo", value = kg?.let { "${num(it)} kg" }, trail = { Chev() }) { sheet = "kg" }; Line()
            ListRow("Kulaç", "Kollar yana açık, parmak ucundan parmak ucuna", p.spanCm?.let { "$it cm" }, trail = { Chev() }) { sheet = "span" }; Line()
            ListRow("İç bacak", "Kasıktan yere", p.legCm?.let { "$it cm" }, trail = { Chev() }) { sheet = "leg" }; Line()
            BodyPhoto(p)
        }
        Btn("Programı göster", { show(Builder.draft(split, p, Store.state)) }, Modifier.fillMaxWidth().padding(horizontal = 24.dp).padding(top = 8.dp, bottom = 16.dp), enabled = ok)
    }
    fun near() = if (cm != null) cm.toDouble() else null
    when (sheet) {
        "cm" -> NumberSheet("Boyun kaç santim?", near(), "cm", false, 230.0, 120.0, onClose = { sheet = null }) { v -> Store.update { it.copy(settings = it.settings.copy(heightCm = v.toInt())) } }
        "kg" -> NumberSheet("Bugün kaç kilosun?", kg, "kg", true, 300.0, 30.0, onClose = { sheet = null }) { v -> Store.update { it.copy(weights = it.weights + (Store.today to v)) } }
        "span" -> NumberSheet("Kulacın kaç santim?", p.spanCm?.toDouble() ?: near(), "cm", false, 250.0, 110.0, onClose = { sheet = null }) { v -> profile { it.copy(spanCm = v.toInt()) } }
        "leg" -> NumberSheet("İç bacağın kaç santim?", p.legCm?.toDouble(), "cm", false, 130.0, 45.0, onClose = { sheet = null }) { v -> profile { it.copy(legCm = v.toInt()) } }
    }
}

@Composable private fun Hint(t: String) = Text(t, Modifier.padding(top = 8.dp), style = Type.meta, color = pal.muted)

@Composable
private fun BodyPhoto(p: Profile) {
    val ctx = LocalContext.current; val go = rememberCoroutineScope()
    var sheet by remember { mutableStateOf(false) }; var busy by remember { mutableStateOf(false) }; var note by remember { mutableStateOf<String?>(null) }
    val photo = rememberPhoto { uri ->
        sheet = false; busy = true
        go.launch {
            val r = runCatching { Scan.body(Scan.load(ctx, uri)) }.onFailure { Log.e("Rustproof", "Fotoğraf ölçülemedi", it) }.getOrNull()
            busy = false; note = if (r == null) "Ölçemedim. Ayakta dur, kollarını düz tut, karşıdan ve boydan çek." else null
            if (r != null) profile { it.copy(photo = r, spanCm = null, legCm = null) }
        }
    }
    val sub = when { busy -> "Ölçülüyor"; note != null -> note; p.photo != null && p.spanCm == null && p.legCm == null -> "Ölçüldü: " + verdict(p.photo); else -> "Mezuran yoksa boydan bir fotoğraf yeter" }
    ListRow("Fotoğraftan ölç", sub, trail = { Chev() }) { if (!busy) sheet = true }
    if (sheet) Sheet({ sheet = false }) {
        Text("Fotoğraftan ölç", style = Type.head)
        Text("Ayakta dur, kollarını düz tutup yana hafif aç. Kamera göbek hizasında, karşıdan ve baştan ayağa görsün. Fotoğraf telefondan çıkmaz ve saklanmaz.", Modifier.padding(top = 8.dp, bottom = 16.dp), style = Type.body, color = pal.muted)
        PhotoButtons(photo)
    }
}
private fun verdict(r: Ratios): String { val t = Builder.traits(null, null, Profile(photo = r))
    return listOf(if ("uzunbacak" in t) "bacaklar uzun" else if ("kisabacak" in t) "bacaklar kısa" else "bacaklar orta", if ("uzunkol" in t) "kollar uzun" else if ("kisakol" in t) "kollar kısa" else "kollar orta").joinToString(", ") }

class Photo(val camera: () -> Unit, val gallery: () -> Unit)
@Composable
private fun rememberPhoto(onPick: (Uri) -> Unit): Photo {
    val ctx = LocalContext.current; val pick by rememberUpdatedState(onPick)
    var shot by rememberSaveable { mutableStateOf<String?>(null) }
    val gallery = rememberLauncherForActivityResult(PickVisualMedia()) { it?.let(pick) }
    val camera = rememberLauncherForActivityResult(TakePicture()) { ok -> if (ok) shot?.let { pick(Uri.parse(it)) } }
    return remember { Photo({
        val dir = File(ctx.cacheDir, "foto").apply { mkdirs() }; dir.listFiles()?.forEach { it.delete() }
        val uri = FileProvider.getUriForFile(ctx, "com.rustproof.app.files", File(dir, "${System.currentTimeMillis()}.jpg")); shot = uri.toString()
        runCatching { camera.launch(uri) }.onFailure { Nav.say("Kamera açılamadı.") }
    }, { gallery.launch(PickVisualMediaRequest(PickVisualMedia.ImageOnly)) }) }
}
@Composable
private fun PhotoButtons(p: Photo, enabled: Boolean = true) = Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
    Btn("Fotoğraf çek", p.camera, Modifier.weight(1f), primary = false, enabled = enabled); Btn("Galeriden seç", p.gallery, Modifier.weight(1f), primary = false, enabled = enabled)
}

@Composable
fun PasteScreen() {
    val ctx = LocalContext.current; val go = rememberCoroutineScope()
    var t by rememberSaveable { mutableStateOf("") }; var busy by remember { mutableStateOf(false) }; var note by rememberSaveable { mutableStateOf<String?>(null) }
    fun read() {
        val d = PlanText.draft(t) ?: PlanText.wish(t, Store.state.settings.profile)?.let { w ->
            if (w.profile.gear.key !in (w.split?.let { Builder.split(it).yer } ?: listOf(w.profile.gear.key)) || (w.split != null && w.profile.days.size !in Builder.split(w.split).gun)) { note = "Bu tür bu kadar günle ya da bu yerde olmuyor. ${Builder.split(w.split!!).counts.joinToString(" ya da ")} gün dene."; return }
            Store.update { s -> s.copy(settings = s.settings.copy(profile = w.profile, heightCm = w.cm ?: s.settings.heightCm), weights = if (w.kg != null) s.weights + (Store.today to w.kg) else s.weights) }
            val p = w.profile; Builder.draft(w.split, p, Store.state, listOf("Anladığım: ${p.days.size} gün, ${p.level.label.lowercase()} düzey, hedef ${p.goal.label.lowercase()}, ${p.gear.label.lowercase()}."))
        }
        note = if (d == null) "Hareket bulamadım. Her satıra bir hareket yaz: Bench press 4x8" else null
        if (d != null) show(d)
    }
    val photo = rememberPhoto { uri ->
        busy = true; note = null
        go.launch {
            val r = runCatching { Scan.text(Scan.load(ctx, uri)) }.onFailure { Log.e("Rustproof", "Fotoğraf okunamadı", it) }.getOrNull()
            busy = false
            if (r.isNullOrBlank()) note = "Fotoğrafta yazı bulamadım. Işığı iyi, düz ve yakın bir fotoğraf dene." else { t = r.take(6000); read() }
        }
    }
    Column(Modifier.fillMaxSize().systemBarsPadding().imePadding()) {
        PageBar("Elimde program var", { Nav.back() })
        Column(Modifier.weight(1f).verticalScroll(rememberScrollState()).padding(horizontal = 24.dp).padding(bottom = 24.dp)) {
            Text("Programını yaz ya da yapıştır. İstersen yalnızca ne istediğini anlat.", Modifier.padding(bottom = 16.dp), style = Type.body, color = pal.muted)
            BasicTextField(t, { t = it.take(6000); note = null }, Modifier.fillMaxWidth().semantics { contentDescription = "Programın" }, textStyle = Type.body.copy(color = pal.ink), cursorBrush = SolidColor(pal.ink), decorationBox = { inner ->
                Box(Modifier.fillMaxWidth().heightIn(min = 240.dp).clip(RoundedCornerShape(12.dp)).background(pal.surface).padding(16.dp)) {
                    if (t.isEmpty()) Text("Pazartesi: Göğüs\nBench press 4x8 60 kg\nKelebek 3x12\n\nya da\n\nHaftada 4 gün, üst alt, kas yapmak istiyorum", style = Type.body, color = pal.muted)
                    inner()
                }
            })
            if (busy || note != null) Text(if (busy) "Fotoğraf okunuyor" else note!!, Modifier.padding(top = 8.dp), style = Type.meta, color = if (busy) pal.muted else pal.rust)
            Spacer(Modifier.height(16.dp)); PhotoButtons(photo, !busy)
            Hint("Fotoğraf telefonda okunur, hiçbir yere gönderilmez. Düzgün el yazısı da olur, basılı yazı daha iyi okunur.")
        }
        Btn("Programı göster", ::read, Modifier.fillMaxWidth().padding(horizontal = 24.dp).padding(top = 8.dp, bottom = 16.dp), enabled = t.isNotBlank() && !busy)
    }
}

/** Kendi programını kurma: önce günler, sonra her günün hareketleri. */
@Composable
fun OwnScreen() {
    val own = Store.state.own; val empty = own.toSortedMap().filterValues { it.exercises.isEmpty() }.keys.firstOrNull()
    Column(Modifier.fillMaxSize().systemBarsPadding()) {
        PageBar("Kendim kurarım", { Nav.back() }) { if (own.isNotEmpty()) IconBtn(Icons.trash, "Baştan başla") { Nav.change("Taslak silindi.") { it.copy(own = emptyMap()) } } }
        Column(Modifier.weight(1f).verticalScroll(rememberScrollState()).padding(horizontal = 24.dp).padding(bottom = 24.dp)) {
            Text("Hangi günler?", Modifier.padding(top = 8.dp, bottom = 8.dp), style = Type.head)
            DayPick(own.keys) { d -> when {
                d !in own -> Store.update { it.copy(own = it.own + (d to blank(it.own))) }
                own.getValue(d).exercises.isEmpty() -> Store.update { it.copy(own = it.own - d) }
                else -> Nav.change("${dayName(d)} çıkarıldı.") { it.copy(own = it.own - d) }
            } }
            if (own.isEmpty()) Hint("Antrenman yapacağın günleri seç, sonra her güne hareket ekle.")
            else { Section("Antrenmanların")
                for ((w, x) in own.toSortedMap()) { val none = x.exercises.isEmpty()
                    ListRow(dayName(w), if (none) "Hareket seç" else "${x.name}, ${x.exercises.size} hareket", if (none) null else "${x.setCount} set", Modifier, lead = { Plate(Status.DONE, x.color, 40.dp) }, trail = { if (none) Icon(Icons.plus, null, Modifier.size(20.dp), tint = pal.muted) else Chev() }) {
                        Nav.open(Page.EditDay(w, true)); if (none) Nav.open(Page.Pick(w, true))
                    }; Line() }
                val sets = Builder.weekly(own)
                if (sets.isNotEmpty()) { Section("Haftalık set"); Hint("Her kas için haftada 10 set iyi bir hedef. Yardımcı çalışan kas yarım sayılır."); Spacer(Modifier.height(8.dp))
                    for ((k, n) in sets) { Row(Modifier.fillMaxWidth().heightIn(min = 40.dp), Arrangement.SpaceBetween, androidx.compose.ui.Alignment.CenterVertically) { Text(k, style = Type.body); Text(num(n), style = Type.item, color = if (n == 0.0) pal.rust else pal.ink) } } }
            }
        }
        if (empty != null) Text("${dayName(empty)} için hareket seç.", Modifier.padding(horizontal = 24.dp), style = Type.meta, color = pal.muted)
        Btn("Programı göster", { show(Draft("Senin programın", listOf("Haftada ${own.size} gün, ${own.values.sumOf { it.setCount }} set."), own.toSortedMap(), own = true)) }, Modifier.fillMaxWidth().padding(horizontal = 24.dp).padding(top = 8.dp, bottom = 16.dp), enabled = own.isNotEmpty() && empty == null)
    }
}

private val ONE = Regex("^(?:Tek (?:kol|bacak)|Yan plank)|lunge|split squat|step up|Pistol", RegexOption.IGNORE_CASE)

@Composable
fun PreviewScreen() {
    val d = Nav.draft ?: run { LaunchedEffect(Unit) { if (Nav.stack.lastOrNull() == Page.Preview) Nav.back() }; return }
    val st = Store.state; val p = st.settings.profile; val start = askFirst()
    // Yazılan programın günleri burada değiştirilebilir; gün sayısı tutunca antrenmanlar sırayla dağılır.
    var days by remember(d.title, d.split) { mutableStateOf(d.program.keys.toSet()) }; var pick by remember { mutableStateOf<String?>(null) }
    val plan = if (days.size == d.program.size) days.sorted().zip(d.program.toSortedMap().values).toMap() else d.program
    fun use() {
        val first = !st.onboarded; val f = { s: AppState -> s.copy(program = plan, own = emptyMap(), onboarded = true, last = Store.today, moved = s.moved.filterKeys { it < Store.today }) }
        Nav.stack.clear(); Nav.tab = if (weekday(Store.today) in plan) Tab.TODAY else Tab.PROGRAM
        if (first) { Store.update(f); Nav.say("Programın hazır.") } else Nav.change("Programın hazır.", f)
        Nav.draft = null
    }
    Column(Modifier.fillMaxSize().systemBarsPadding()) {
        PageBar(d.title, { Nav.back() })
        Column(Modifier.weight(1f).verticalScroll(remember(d.title, d.split) { ScrollState(0) }).padding(horizontal = 24.dp).padding(bottom = 24.dp)) {
            for (w in d.why) Text(w, Modifier.padding(bottom = 8.dp), style = Type.body, color = pal.muted)
            if (d.written) { Text("Günler", Modifier.padding(top = 8.dp), style = Type.head); DayPick(days) { x -> days = if (x in days) days - x else days + x }; if (days.size != d.program.size) Text("${d.program.size} gün seç.", style = Type.meta, color = pal.rust) }
            for ((w, x) in plan) {
                Row(Modifier.fillMaxWidth().padding(top = 24.dp, bottom = 8.dp), Arrangement.spacedBy(16.dp), androidx.compose.ui.Alignment.CenterVertically) {
                    Plate(Status.DONE, x.color, 40.dp)
                    Column(Modifier.weight(1f)) { Text(x.name, style = Type.head); Text("${dayName(w)}, ${x.setCount} set", style = Type.meta, color = pal.muted) }
                }
                x.exercises.forEachIndexed { i, e ->
                    val n = d.notes[e.id]
                    ListRow(e.name, "${e.sets} set, ${load(e.kg, e.reps, e.name)}" + (if (ONE.containsMatchIn(e.name)) ", her yan" else "") + (if (n == null) "" else if (n.isEmpty()) "\nKütüphanede bulamadım, seçmek için dokun" else "\nYazdığın: $n"),
                        trail = if (n != null || Library.indexOf(e.name) >= 0) ({ Chev() }) else null, onClick = if (n != null) ({ pick = e.id }) else Library.indexOf(e.name).takeIf { it >= 0 }?.let { at -> { Nav.open(Page.Info(at)) } })
                    if (i < x.exercises.lastIndex) Line()
                }
            }
            if (!d.own) { Spacer(Modifier.height(24.dp)); Btn("Hareketleri değiştir", { val f = { s: AppState -> s.copy(own = plan) }; if (st.own.isEmpty()) Store.update(f) else Nav.change("Önceki taslağının yerine geçti.", f); Nav.open(Page.Own) }, Modifier.fillMaxWidth(), primary = false) }
            if (d.split != null) {
                val more = Builder.fits(p).filter { it.id != d.split }
                if (more.isNotEmpty()) { Section("${p.days.size} güne uyan başka türler"); for (s in more) { ListRow(s.ad, s.n, trail = { Chev() }) { Nav.draft = Builder.draft(s.id, p, st) }; Line() } }
            }
            Hint("Ağırlıklar tahmini. İlk gün hafif başla, sette 3-4 tekrar daha yapabilecekken bırak. Ağrı yapan hareketi değiştir.")
        }
        pick?.let { id -> d.program.values.flatMap { it.exercises }.firstOrNull { it.id == id }?.let { e -> val typed = d.notes[id]?.ifEmpty { null } ?: e.name
            NameSheet(typed, e.name, { pick = null }) { at -> Nav.draft = d.named(typed, Library.all[at].a, st.best); Store.update { s -> s.copy(settings = s.settings.copy(names = s.settings.names + (Names.key(typed) to Library.all[at].a))) }; pick = null } } }
        Btn("Bu programı kullan", { if (st.onboarded) use() else start(::use) }, Modifier.fillMaxWidth().padding(horizontal = 24.dp).padding(top = 8.dp, bottom = 16.dp), enabled = days.size == d.program.size)
    }
}

/** Yazılan adı kütüphanedeki harekete elle bağlama. */
@Composable
private fun NameSheet(typed: String, now: String, onClose: () -> Unit, onPick: (Int) -> Unit) = Sheet(onClose) {
    var q by remember { mutableStateOf("") }; val hits = remember(q, typed) { if (q.isBlank()) Names.close(typed, 8) else Library.search(q, null, null).take(20) }
    Text(typed, Modifier.padding(bottom = 8.dp), style = Type.head)
    Text("Hangi hareket olduğunu seç. Bu adı bir daha yazarsan hatırlarım.", Modifier.padding(bottom = 16.dp), style = Type.meta, color = pal.muted)
    Field(q, "Kütüphanede ara") { q = it }
    Column(Modifier.padding(top = 8.dp).heightIn(min = 320.dp).weight(1f, false).verticalScroll(rememberScrollState())) {
        if (hits.isEmpty()) Text(if (q.isBlank()) "Yakın bir hareket bulamadım. Yukarıdan arayabilirsin." else "Eşleşen hareket yok.", Modifier.padding(vertical = 16.dp), style = Type.meta, color = pal.muted)
        hits.forEachIndexed { n, i -> val m = Library.all[i]
            ListRow(m.a, "${Library.muscles[m.k]}, ${m.q.lowercase(java.util.Locale.forLanguageTag("tr-TR"))}", lead = { Thumb(i) }, trail = { if (m.a == now) Icon(Icons.check, "Seçili", Modifier.size(20.dp)) }) { onPick(i) }
            if (n < hits.lastIndex) Line()
        }
    }
}
