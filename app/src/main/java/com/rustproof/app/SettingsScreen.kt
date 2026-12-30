package com.rustproof.app

import android.Manifest
import android.app.AlarmManager
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.provider.Settings as Sys
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts.*
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect

private fun set(f: (Settings) -> Settings) = Store.update { it.copy(settings = f(it.settings)) }
@Composable internal fun Chev() = Icon(Icons.chevron, null, Modifier.size(20.dp), tint = pal.muted)

@Composable
fun SettingsScreen() {
    val st = Store.state; val s = st.settings; val ctx = LocalContext.current
    var sheet by remember { mutableStateOf<String?>(null) }
    val export = rememberLauncherForActivityResult(CreateDocument("application/json")) { uri ->
        if (uri != null) Nav.say(if (runCatching { ctx.contentResolver.openOutputStream(uri, "wt")!!.use { it.write(Store.export().encodeToByteArray()) } }.isSuccess) tx("Yedek kaydedildi.") else tx("Yedek kaydedilemedi."))
    }
    val import = rememberLauncherForActivityResult(OpenDocument()) { uri ->
        if (uri != null) {
            val before = Store.state
            val ok = runCatching { ctx.contentResolver.openInputStream(uri)!!.use { it.readBytes().decodeToString() } }.getOrNull()?.let { Store.import(it) } == true
            Nav.say(if (ok) tx("Yedek yüklendi.") else tx("Bu dosya bir Rustproof yedeği değil."), if (ok) before else null)
        }
    }
    Column(Modifier.fillMaxSize().systemBarsPadding()) {
        PageBar(tx("Ayarlar"), { Nav.back() })
        Column(Modifier.weight(1f).verticalScroll(rememberScrollState()).padding(horizontal = 24.dp).padding(bottom = 32.dp)) {
            Segments(listOf(ThemeMode.LIGHT to tx("Beyaz"), ThemeMode.DARK to tx("Siyah"), ThemeMode.SYSTEM to tx("Telefona uy")), s.theme) { v -> set { it.copy(theme = v) } }
            Section(if (Lang.en) "Language" else "Dil / Language")
            Segments(Language.entries.map { it to it.label }, s.lang) { v -> set { it.copy(lang = v) }; Reminders.createChannels(ctx) }
            Section(tx("Hatırlatmalar"))
            ListRow(tx("Hatırlatma ayarları"), listOf(s.trainOn, s.creatineOn, s.proteinOn, s.weighOn).count { it }.plus(st.custom.count { it.on }).let { tx("{0} hatırlatma açık", it) }, trail = { Chev() }) { Nav.open(Page.Reminders) }
            Section(tx("Antrenman"))
            ListRow(tx("Set arası dinlenme"), value = if (s.restSeconds == 0) tx("Kapalı") else tx("{0} sn", s.restSeconds), trail = { Chev() }) { sheet = "rest" }; Line()
            ListRow(tx("Ses"), tx("Medya sesinden çalar"), trail = { Toggle(s.sound, tx("Ses")) { v -> set { it.copy(sound = v) }; if (v) Fx.record() } })
            if (s.sound) Segments(SoundPack.entries.map { it to it.label }, s.soundPack, Modifier.padding(bottom = 16.dp)) { v -> set { it.copy(soundPack = v) }; Fx.record() }
            Line()
            ListRow(tx("Titreşim"), trail = { Toggle(s.haptics, tx("Titreşim")) { v -> set { it.copy(haptics = v) }; if (v) Fx.tick(3) } }); Line()
            ListRow(if (st.pause != null) tx("Molayı bitir") else tx("Mola ver"), if (st.pause != null) tx("Dönüş {0}", longDate(st.pause.to)) else tx("Hastalık, sakatlık ya da tatil"), trail = { Chev() }) { if (st.pause != null) Nav.change(tx("Mola bitti.")) { it.copy(pause = null) } else sheet = "pause" }
            Section(tx("Uygulama"))
            ListRow(tx("Yeni sürümü denetle"), tx("Günde bir kez GitHub'a bakar, kayıtlarını göndermez"), trail = { Toggle(s.updates, tx("Yeni sürümü denetle")) { v -> set { it.copy(updates = v) } } }); Line()
            ListRow(tx("Şimdi denetle"), if (Update.asking) tx("Bakılıyor") else tx("Sürüm {0}", Update.version), trail = { Chev() }) { Update.ask() }
            if (Update.state !is Update.State.None) Box(Modifier.padding(top = 8.dp)) { UpdateCard() }
            Section(tx("Veriler"))
            Text(tx("Kayıtların yalnızca bu telefonda durur."), style = Type.meta, color = pal.muted)
            ListRow(tx("Yedek al"), tx("Kayıtlarını dosyaya yazar"), trail = { Chev() }) { export.launch("rustproof-${Store.today}.json") }; Line()
            ListRow(tx("Yedekten yükle"), trail = { Chev() }) { import.launch(arrayOf("application/json", "application/octet-stream", "text/plain")) }; Line()
            if (st.sample) ListRow(tx("Örnek verilerden çık"), tx("Kendi kayıtlarına dönersin"), trail = { Chev() }) { Store.leaveSample(); Nav.stack.clear(); Nav.tab = Tab.TODAY }
            else ListRow(tx("Örnek verilerle gez"), tx("Kendi kayıtların saklanır, istediğinde dönersin"), trail = { Chev() }) { Store.loadSample(); Nav.stack.clear(); Nav.tab = Tab.TODAY }
            // Örnekteyken silinecek şey örnek; kendi kayıtlarına dönmenin tek yolu yukarıdaki satır.
            if (!st.sample) Line()
            if (!st.sample) ListRow(tx("Geçmişi sil"), tx("Programın ve ayarların kalır"), trail = { Chev() }) { Nav.change(tx("Geçmiş silindi.")) { AppState(last = it.last, onboarded = true, program = it.program, own = it.own, settings = it.settings, custom = it.custom) } }
            Text(tx("Kas haritası BodyParts3D, © DBCLS, CC BY 4.0"), Modifier.padding(top = 24.dp), style = Type.label, color = pal.muted)
        }
    }
    when (sheet) {
        "rest" -> NumberSheet(tx("Set arası dinlenme"), s.restSeconds.toDouble(), tx("sn"), false, 900.0, 0.0, onClose = { sheet = null }) { v -> set { it.copy(restSeconds = v.toInt()) } }
        "pause" -> Sheet({ sheet = null }) { PauseOptions { sheet = null; Nav.stack.clear(); Nav.tab = Tab.TODAY } }
    }
}

@Composable
fun RemindersScreen() {
    val st = Store.state; val s = st.settings; val ctx = LocalContext.current
    var sheet by remember { mutableStateOf<String?>(null) }
    var own by remember { mutableStateOf<Reminder?>(null) }
    var allowed by remember { mutableStateOf(true) }
    var exact by remember { mutableStateOf(true) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        allowed = NotificationManagerCompat.from(ctx).areNotificationsEnabled()
        exact = ctx.getSystemService(AlarmManager::class.java).canScheduleExactAlarms()
        Reminders.schedule(ctx)
    }
    fun system() = ctx.startActivity(Intent(Sys.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Sys.EXTRA_APP_PACKAGE, ctx.packageName))
    val ask = rememberLauncherForActivityResult(RequestPermission()) { ok -> allowed = ok; if (!ok) system() }

    Column(Modifier.fillMaxSize().systemBarsPadding()) {
        PageBar(tx("Hatırlatmalar"), { Nav.back() })
        Column(Modifier.weight(1f).verticalScroll(rememberScrollState()).padding(horizontal = 24.dp).padding(bottom = 32.dp)) {
            if (!allowed) Notice(tx("Bildirimler kapalı"), tx("Açmadan hiçbir hatırlatma gelmez."), tx("Aç")) {
                if (Build.VERSION.SDK_INT >= 33 && ContextCompat.checkSelfPermission(ctx, Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) ask.launch(Manifest.permission.POST_NOTIFICATIONS) else system()
            } else if (!exact) Notice(tx("Hatırlatmalar birkaç dakika gecikebilir"), tx("Tam saatinde gelmesi için alarm izni ver."), tx("İzin ver")) {
                ctx.startActivity(Intent(Sys.ACTION_REQUEST_SCHEDULE_EXACT_ALARM, Uri.parse("package:${ctx.packageName}")))
            }
            Rem(tx("Antrenman"), tx("Her antrenman günü"), s.trainAt, s.trainOn, { sheet = "train" }) { v -> set { it.copy(trainOn = v) } }; Line()
            Rem(tx("Kreatin"), tx("Her gün, {0}", tx(s.creatineDose)), s.creatineAt, s.creatineOn, { sheet = "creatine" }) { v -> Store.update { it.copy(settings = it.settings.copy(creatineOn = v), snooze = it.snooze - "CREATINE") } }
            if (s.creatineOn) ListRow(tx("Kreatin miktarı"), value = tx(s.creatineDose), trail = { Chev() }) { sheet = "cdose" }
            Line()
            Rem(tx("Protein"), tx("Antrenman bitince"), tx("{0} dk", s.proteinAfter), s.proteinOn, { sheet = "protein" }) { v -> Store.update { it.copy(settings = it.settings.copy(proteinOn = v), snooze = it.snooze - "PROTEIN") } }
            if (s.proteinOn) ListRow(tx("Protein miktarı"), value = tx(s.proteinDose), trail = { Chev() }) { sheet = "pdose" }
            Line()
            Rem(tx("Tartı"), tx("Her {0}", dayName(s.weighDay).let { if (Lang.en) it else lower(it) }), s.weighAt, s.weighOn, { sheet = "weigh" }) { v -> Store.update { it.copy(settings = it.settings.copy(weighOn = v), snooze = it.snooze - "WEIGH") } }
            if (s.weighOn) DayPick(setOf(s.weighDay)) { d -> set { it.copy(weighDay = d) } }
            Section(tx("Kendi hatırlatmaların"))
            if (st.custom.isEmpty()) Text(tx("Su, vitamin, uyku. Ne istersen ekle."), Modifier.padding(bottom = 16.dp), style = Type.body, color = pal.muted)
            for (r in st.custom) {
                Rem(r.title, dayText(r.days), r.time, r.on, { own = r }, { own = r }) { v -> Store.update { x -> x.copy(custom = x.custom.map { if (it.id == r.id) Reminders.settle(r.copy(on = v)) else it }, snooze = x.snooze - "CUSTOM:${r.id}") } }; Line()
            }
            Spacer(Modifier.height(16.dp))
            Btn(tx("Hatırlatma ekle"), { own = Reminder("", "20:00", (1..7).toSet(), id = "") }, Modifier.fillMaxWidth(), primary = false, icon = Icons.plus)
            TextBtn(tx("Deneme bildirimi gönder"), Modifier.fillMaxWidth().padding(top = 8.dp), pal.muted) { Reminders.show(ctx, Kind.CREATINE) }
        }
    }
    when (sheet) {
        "train" -> TimeSheet(tx("Antrenman saati"), s.trainAt, { sheet = null }) { v -> set { it.copy(trainAt = v) } }
        "creatine" -> TimeSheet(tx("Kreatin saati"), s.creatineAt, { sheet = null }) { v -> set { it.copy(creatineAt = v) } }
        "weigh" -> TimeSheet(tx("Tartı saati"), s.weighAt, { sheet = null }) { v -> set { it.copy(weighAt = v) } }
        "protein" -> NumberSheet(tx("Antrenmandan kaç dakika sonra?"), s.proteinAfter.toDouble(), tx("dk"), false, 300.0, 1.0, onClose = { sheet = null }) { v -> set { it.copy(proteinAfter = v.toInt()) } }
        "cdose" -> TextSheet(tx("Kreatin miktarı"), tx(s.creatineDose), { sheet = null }) { v -> set { it.copy(creatineDose = v) } }
        "pdose" -> TextSheet(tx("Protein miktarı"), tx(s.proteinDose), { sheet = null }) { v -> set { it.copy(proteinDose = v) } }
    }
    own?.let { r -> OwnReminder(r) { own = null } }
}

@Composable
private fun Rem(title: String, sub: String, value: String, on: Boolean, onTime: () -> Unit, onRow: (() -> Unit)? = null, onToggle: (Boolean) -> Unit) = ListRow(title, sub, trail = {
    Box(Modifier.heightIn(min = 48.dp).clip(RoundedCornerShape(12.dp)).background(pal.surface).clickable(role = Role.Button, onClickLabel = tx("Değiştir"), onClick = onTime).padding(horizontal = 16.dp), Alignment.Center) { Text(value, style = Type.item, color = if (on) pal.ink else pal.muted) }
    Toggle(on, title, onToggle)
}, onClick = onRow)

@Composable
private fun Notice(t: String, b: String, a: String, onClick: () -> Unit) = Column(Modifier.fillMaxWidth().padding(bottom = 16.dp).clip(RoundedCornerShape(12.dp)).background(pal.surface).padding(16.dp)) {
    Text(t, style = Type.item); Text(b, Modifier.padding(top = 4.dp, bottom = 16.dp), style = Type.meta, color = pal.muted)
    Btn(a, onClick, Modifier.fillMaxWidth(), height = 48.dp)
}

private fun dayText(d: Set<Int>) = when { d.size == 7 -> tx("Her gün"); d == setOf(1, 2, 3, 4, 5) -> tx("Hafta içi"); d == setOf(6, 7) -> tx("Hafta sonu"); else -> d.sorted().joinToString(", ") { DAYS_SHORT[it - 1] } }

@Composable
internal fun DayPick(days: Set<Int>, onPick: (Int) -> Unit) = Row(Modifier.fillMaxWidth().padding(vertical = 8.dp), Arrangement.SpaceBetween) {
    for (d in 1..7) {
        val on = d in days
        Box(Modifier.size(44.dp).clip(CircleShape).background(if (on) pal.ink else pal.surface).clickable(role = Role.Checkbox, onClickLabel = dayName(d)) { Fx.step(); onPick(d) }, Alignment.Center) { Text(DAYS_SHORT[d - 1], style = Type.label, color = if (on) pal.bg else pal.ink) }
    }
}

@Composable
private fun TextSheet(title: String, value: String, onClose: () -> Unit, onDone: (String) -> Unit) {
    var t by remember { mutableStateOf(value) }
    Sheet(onClose) {
        Text(title, Modifier.padding(bottom = 16.dp), style = Type.head)
        Field(t, tx("Örneğin 5 g"), max = 20) { t = it }
        Spacer(Modifier.height(16.dp))
        Btn(tx("Kaydet"), { onDone(t.trim()); onClose() }, Modifier.fillMaxWidth(), enabled = t.isNotBlank())
    }
}

@Composable
private fun OwnReminder(r: Reminder, onClose: () -> Unit) {
    val new = r.id.isEmpty()
    var title by remember { mutableStateOf(r.title) }
    var time by remember { mutableStateOf(r.time) }
    var days by remember { mutableStateOf(r.days) }
    var clock by remember { mutableStateOf(false) }
    if (clock) TimeSheet(tx("Saat"), time, { clock = false }) { time = it }
    else Sheet(onClose) {
        Text(if (new) tx("Yeni hatırlatma") else tx("Hatırlatmayı düzenle"), Modifier.padding(bottom = 16.dp), style = Type.head)
        Field(title, tx("Ne hatırlatayım? Örneğin su iç")) { title = it }
        ListRow(tx("Saat"), value = time, trail = { Chev() }) { clock = true }
        DayPick(days) { d -> days = if (d in days) days - d else days + d }
        Spacer(Modifier.height(16.dp))
        Btn(tx("Kaydet"), {
            val n = Reminders.settle(r.copy(title = title.trim(), time = time, days = days, on = true, id = r.id.ifEmpty { newId() }))
            Store.update { s -> s.copy(custom = if (new) s.custom + n else s.custom.map { if (it.id == r.id) n else it }) }
            onClose()
        }, Modifier.fillMaxWidth(), enabled = title.isNotBlank() && days.isNotEmpty())
        if (!new) TextBtn(tx("Sil"), Modifier.fillMaxWidth().padding(top = 4.dp), pal.rust) { onClose(); Nav.change(tx("Hatırlatma silindi.")) { s -> s.copy(custom = s.custom.filter { it.id != r.id }, snooze = s.snooze - "CUSTOM:${r.id}") } }
    }
}

@Composable
fun Onboarding() = Column(Modifier.fillMaxSize().systemBarsPadding().verticalScroll(rememberScrollState()).padding(horizontal = 24.dp, vertical = 24.dp)) {
    val start = askFirst()
    Row(Modifier.fillMaxWidth().padding(top = 16.dp, bottom = 32.dp), Arrangement.spacedBy(8.dp)) {
        Plate(Status.DONE, PlateColor.RED, 74.dp); Plate(Status.DONE, PlateColor.BLUE, 74.dp, pr = true); Plate(Status.MISSED, PlateColor.YELLOW, 74.dp); Plate(null, PlateColor.GREEN, 74.dp)
    }
    Text("Rustproof", style = Type.hero)
    Text(tx("Her set plakanın bir dilimini doldurur. Antrenmanı bitirince plaka senin olur. Yapmazsan paslanır."), Modifier.padding(top = 8.dp, bottom = 24.dp), style = Type.body, color = pal.muted)
    Text(tx("Programını kuralım"), style = Type.head)
    StartRows()
    ListRow(tx("Sonra yaparım"), tx("Uygulamaya programsız gir"), trail = { Chev() }) { start { Store.update { it.copy(onboarded = true, last = Store.today) }; Nav.tab = Tab.PROGRAM } }; Line()
    TextBtn(tx("Önce örnek verilerle gez"), Modifier.fillMaxWidth().padding(top = 16.dp), pal.muted) { start { Store.loadSample() } }
}

/** İlk kurulum biterken bildirim iznini sorar, cevap ne olursa olsun devam eder. */
@Composable
internal fun askFirst(): (() -> Unit) -> Unit {
    var after by remember { mutableStateOf<(() -> Unit)?>(null) }
    val ask = rememberLauncherForActivityResult(RequestPermission()) { after?.invoke() }
    return { f -> if (Build.VERSION.SDK_INT >= 33) { after = f; ask.launch(Manifest.permission.POST_NOTIFICATIONS) } else f() }
}
