package com.rustproof.app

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
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import java.time.LocalTime

@Composable
fun TodayScreen() {
    val st = Store.state; val today = Store.today
    val plan = st.planOn(today); val open = st.openOn(today); val rec = st.history[today]
    val next = st.nextPlanned(today)
    var daySheet by remember { mutableStateOf<String?>(null) }
    var rustSheet by remember { mutableStateOf(false) }
    val title = when { rec != null -> tx("Bugün tamam"); st.pausedOn(today) -> tx("Moladasın"); open -> plan!!.title; else -> tx("Dinlenme günü") }
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(horizontal = 24.dp).padding(bottom = 24.dp)) {
        Header(title, longDate(today)) { Nav.open(Page.Settings) }
        UpdateCard()
        Row(Modifier.fillMaxWidth()) {
            val monday = plus(today, 1 - weekday(today))
            for (i in 0..6) { val d = plus(monday, i); DayCell(st, d, today, Modifier.weight(1f), DAYS_SHORT[i]) { daySheet = d } }
        }
        Spacer(Modifier.height(24.dp))
        val y = st.rusty(today)
        if (y != null && st.active == null) {
            RustRow(st.history[y]!!) { rustSheet = true }
            Spacer(Modifier.height(24.dp))
        }
        if (st.active != null) {
            Btn(tx("Telafi antrenmanına dön"), { Nav.open(Page.Workout) }, Modifier.fillMaxWidth(), primary = false)
            Spacer(Modifier.height(16.dp))
        }
        when {
            rec != null -> {
                Plate(rec.status, rec.color, 208.dp, Modifier.align(Alignment.CenterHorizontally).padding(vertical = 4.dp).landing(rec.color.ink.main), rec.prs > 0, rec.title, today)
                Spacer(Modifier.height(16.dp))
                Text(summary(rec), Modifier.align(Alignment.CenterHorizontally), style = Type.item)
                if (next != null) Text(tx("Sıradaki {0}, {1}", st.planOn(next)!!.title, longDate(next)), Modifier.align(Alignment.CenterHorizontally).padding(top = 4.dp), style = Type.meta, color = pal.muted)
            }
            st.pausedOn(today) -> {
                Text(tx("Dönüş {0}. Mola günleri paslanmaz ve oranını düşürmez.", longDate(st.pause!!.to)), style = Type.body, color = pal.muted)
                Spacer(Modifier.height(16.dp))
                Btn(tx("Molayı bitir"), { Nav.change(tx("Mola bitti.")) { it.copy(pause = null) } }, Modifier.fillMaxWidth(), primary = false)
            }
            open -> OpenWorkout(st, today, plan!!)
            next != null -> {
                val w = st.planOn(next)!!
                PlateProgress(st.sets(next).map { it.copy(done = false) }, w.color, 208.dp, Modifier.align(Alignment.CenterHorizontally).landing(pal.raised, .97f, .69f), showCount = false)
                Spacer(Modifier.height(16.dp))
                Text(w.title, Modifier.align(Alignment.CenterHorizontally), style = Type.head)
                Text(longDate(next), Modifier.align(Alignment.CenterHorizontally), style = Type.meta, color = pal.muted)
                Spacer(Modifier.height(16.dp))
                Btn(tx("Bugüne al"), { Nav.change(tx("Antrenman bugüne alındı.")) { it.move(next, today) } }, Modifier.fillMaxWidth(), primary = false)
            }
            else -> {
                Text(tx("Programında antrenman yok."), style = Type.body, color = pal.muted)
                Spacer(Modifier.height(16.dp))
                Btn(tx("Program oluştur"), { Nav.tab = Tab.PROGRAM }, Modifier.fillMaxWidth())
            }
        }
        SupplementRows(st, today)
        if (open) {
            Section(tx("Hareketler"))
            for (g in st.sets(today).groupBy { it.ex.id }.values) {
                val f = g.first(); val d = g.count { it.done }
                ListRow(f.ex.title, tx("{0} set, {1}", g.size, load(f.kg, f.reps, f.ex.name)), trail = {
                    if (d == g.size) Icon(Icons.check, tx("Tamam"), Modifier.size(22.dp)) else if (d > 0) Text("$d/${g.size}", style = Type.item)
                }, onClick = Library.indexOf(f.ex.name).takeIf { it >= 0 }?.let { i -> { Nav.open(Page.Info(i)) } })
                Line()
            }
        }
    }
    daySheet?.let { d -> DaySheet(d) { daySheet = null } }
    if (rustSheet && y() != null) RustSheet { rustSheet = false }
}
private fun y() = Store.state.rusty(Store.today)

@Composable
private fun ColumnScope.OpenWorkout(st: AppState, today: String, plan: Workout) {
    val sets = st.sets(today); val done = sets.count { it.done }
    PlateProgress(sets, plan.color, 216.dp, Modifier.align(Alignment.CenterHorizontally).landing(pal.raised, .97f, .69f))
    Spacer(Modifier.height(24.dp))
    if (sets.isEmpty()) { Btn(tx("Hareket ekle"), { Nav.open(Page.EditDay(st.moved[today] ?: weekday(today))) }, Modifier.fillMaxWidth()); return }
    Btn(if (done > 0) tx("Devam et") else tx("Antrenmana başla"), { Store.update { it.startToday() }; Nav.open(Page.Workout) }, Modifier.fillMaxWidth(), height = 56.dp)
    if (done == 0) Row(Modifier.fillMaxWidth().padding(top = 4.dp), Arrangement.SpaceEvenly) {
        val short = st.sessions[today]?.short == true
        TextBtn(if (short) tx("Tam antrenmana dön") else tx("Kısa yap, 6 set"), color = pal.muted) { Store.update { if (short) it.copy(sessions = it.sessions - today) else it.startShort(today) } }
        TextBtn(tx("Yarına taşı"), color = pal.muted) {
            val t = plus(today, 1); val busy = st.planOn(t)
            if (busy != null) Nav.say(tx("Yarın zaten {0} var.", busy.title)) else Nav.change(tx("Antrenman yarına taşındı.")) { it.move(today, t) }
        }
    }
}

fun summary(r: Record) = buildList { add(tx("{0} set", r.sets)); if (r.volume > 0) add("${num(r.volume.toLong())} kg"); if (r.minutes > 0) add(tx("{0} dk", r.minutes)); if (r.prs > 0) add(tx("{0} rekor", r.prs)) }.joinToString(", ")

@Composable
fun DayCell(st: AppState, d: String, today: String, modifier: Modifier, label: String, onClick: () -> Unit) {
    val r = st.history[d]; val p = if (d >= today) st.planOn(d) else null; val now = d == today
    Column(modifier.clip(RoundedCornerShape(12.dp)).background(if (now) pal.surface else Color.Transparent).clickable(role = Role.Button, onClick = onClick).semantics { contentDescription = longDate(d) + ", " + statusText(r, p) }.padding(vertical = 8.dp), horizontalAlignment = Alignment.CenterHorizontally) {
        Box(Modifier.size(34.dp), Alignment.Center) {
            when {
                r != null -> Plate(r.status, r.color, 34.dp, pr = r.prs > 0)
                p != null -> Plate(if (st.pausedOn(d)) Status.PAUSED else null, p.color, 34.dp)
                else -> Box(Modifier.size(6.dp).clip(CircleShape).background(pal.raised))
            }
        }
        Spacer(Modifier.height(8.dp))
        Text(label, style = Type.label, color = if (now) pal.ink else pal.muted)
    }
}
private fun statusText(r: Record?, p: Workout?) = when (r?.status) { Status.DONE -> tx("{0} yapıldı", r.title); Status.SHORT -> tx("{0}, kısa yapıldı", r.title); Status.MISSED -> tx("{0} yapılmadı, paslı", r.title); Status.PAUSED -> tx("mola"); null -> p?.title ?: tx("dinlenme") }

@Composable
private fun RustRow(r: Record, onClick: () -> Unit) = Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(12.dp)).background(pal.surface).clickable(role = Role.Button, onClick = onClick).padding(horizontal = 16.dp, vertical = 16.dp), verticalAlignment = Alignment.CenterVertically) {
    Plate(Status.MISSED, r.color, 44.dp)
    Column(Modifier.weight(1f).padding(horizontal = 16.dp)) {
        Text(tx("Dünkü plaka paslandı"), style = Type.item)
        Text(tx("Temizlemek için {0} saatin var", 24 - LocalTime.now().hour), style = Type.meta, color = pal.rust)
    }
    Icon(Icons.chevron, null, tint = pal.muted)
}

@Composable
private fun RustSheet(onClose: () -> Unit) {
    val st = Store.state; val today = Store.today; val r = st.history[st.rusty(today) ?: return]!!
    var pause by remember { mutableStateOf(false) }
    Sheet(onClose) {
        if (pause) PauseOptions(onClose) else {
            Text(tx("{0} yapılmadı", r.title), style = Type.head)
            Text(if (st.openOn(today)) tx("Bugün kendi antrenmanın da var, o yüzden telafi 6 set. Bitirince pas temizlenir.") else tx("Antrenmanı bugün yaparsan pas temizlenir."), Modifier.padding(top = 8.dp, bottom = 24.dp), style = Type.body, color = pal.muted)
            Btn(tx("Telafi et"), { onClose(); Nav.go("recover") }, Modifier.fillMaxWidth())
            Spacer(Modifier.height(8.dp))
            Btn(tx("Paslı kalsın"), { onClose(); val y = st.rusty(today)!!; Reminders.cancel(App.ctx, Kind.RUST); Nav.change(tx("Gün kapandı, plaka paslı kaldı.")) { it.copy(closed = it.closed + y) } }, Modifier.fillMaxWidth(), primary = false)
            TextBtn(tx("Hastayım veya sakatım"), Modifier.fillMaxWidth().padding(top = 4.dp), pal.muted) { pause = true }
        }
    }
}

@Composable
fun ColumnScope.PauseOptions(onClose: () -> Unit) {
    val today = Store.today
    Text(tx("Mola ver"), style = Type.head)
    Text(tx("Hastalık, sakatlık ya da tatil. Mola günleri paslanmaz ve oranını düşürmez.") + if (Store.state.pauseFor(today, 1).history[plus(today, -1)]?.status == Status.PAUSED) tx(" Dün de molaya sayılır.") else "", Modifier.padding(top = 8.dp, bottom = 8.dp), style = Type.body, color = pal.muted)
    for ((d, l) in listOf(3 to tx("3 gün"), 7 to tx("1 hafta"), 14 to tx("2 hafta"))) {
        ListRow(l, value = null, sub = tx("Dönüş {0}", longDate(plus(today, d))), trail = { Icon(Icons.chevron, null, tint = pal.muted) }) { onClose(); Nav.change(tx("Mola başladı.")) { it.pauseFor(today, d) } }
        Line()
    }
}

@Composable
private fun SupplementRows(st: AppState, today: String) {
    val s = st.settings; val x = st.supplements[today] ?: Supplements()
    if (!s.creatineOn && !s.proteinOn) return
    Section(tx("Takviye"))
    if (s.creatineOn) CheckRow(tx("Kreatin"), if (x.creatine) tx("Alındı") else tx("{0}, saat {1}", tx(s.creatineDose), s.creatineAt), x.creatine) { take(true, !x.creatine) }
    if (s.creatineOn && s.proteinOn) Line()
    if (s.proteinOn) CheckRow(tx("Protein"), if (x.protein) tx("Alındı") else tx("{0}, antrenmandan {1} dk sonra", tx(s.proteinDose), s.proteinAfter), x.protein) { take(false, !x.protein) }
}
fun take(creatine: Boolean, on: Boolean, day: String = Store.today) {
    Store.update { it.take(day, creatine, on, reminded = day == Store.today) }
    if (on) { Fx.supplement(); if (day == Store.today) Reminders.cancel(App.ctx, if (creatine) Kind.CREATINE else Kind.PROTEIN) } else Fx.undo()
}

@Composable
fun CheckRow(title: String, sub: String, on: Boolean, onClick: () -> Unit) = ListRow(title, sub, modifier = Modifier.semantics { this[androidx.compose.ui.semantics.SemanticsProperties.ToggleableState] = if (on) androidx.compose.ui.state.ToggleableState.On else androidx.compose.ui.state.ToggleableState.Off }, trail = {
    Box(Modifier.size(32.dp).clip(CircleShape).background(if (on) pal.ink else Color.Transparent).border(2.dp, if (on) pal.ink else pal.muted, CircleShape), Alignment.Center) { if (on) Icon(Icons.check, null, Modifier.size(18.dp), tint = pal.bg) }
}, onClick = onClick)

@Composable
fun DaySheet(d: String, onClose: () -> Unit) {
    val st = Store.state; val r = st.history[d]; val p = st.planOn(d)
    Sheet(onClose) {
        Text(longDate(d), style = Type.meta, color = pal.muted)
        Text(r?.title ?: p?.title?.takeIf { d >= Store.today } ?: tx("Dinlenme"), style = Type.head)
        if (r != null) {
            Plate(r.status, r.color, 184.dp, Modifier.align(Alignment.CenterHorizontally).padding(top = 16.dp), r.prs > 0, r.title, d)
            Text(when (r.status) { Status.MISSED -> tx("Yapılmadı, plaka paslı."); Status.PAUSED -> tx("Mola günü."); Status.SHORT -> tx("Kısa antrenman. {0}", summary(r)); Status.DONE -> summary(r) }, Modifier.align(Alignment.CenterHorizontally).padding(vertical = 16.dp), style = Type.item)
            if (r.status == Status.DONE || r.status == Status.SHORT) for ((n, h) in st.lifts) h[d]?.let { l -> Row(Modifier.fillMaxWidth().padding(vertical = 8.dp)) { Text(moveName(n), Modifier.weight(1f), style = Type.body); Text(load(l.kg, l.reps, n), style = Type.item) } }
        } else if (p != null && d >= Store.today) for (e in p.exercises) Row(Modifier.fillMaxWidth().padding(vertical = 8.dp)) { Text(e.title, Modifier.weight(1f), style = Type.body); Text("${e.sets} × ${e.reps}" + Library.unit(e.name).let { if (it == "tekrar") "" else " ${tx(it)}" }, style = Type.item) }
    }
}
