package com.rustproof.app

import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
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

@Composable
fun HistoryScreen() {
    val st = Store.state; val today = Store.today; val s = st.stats(today)
    var sheet by remember { mutableStateOf<String?>(null) }
    val monday = plus(today, 1 - weekday(today))
    val first = st.history.keys.minOrNull()
    val weeks = if (first == null) 1 else (daysBetween(plus(first, 1 - weekday(first)), monday) / 7).toInt() + 1
    LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(start = 24.dp, end = 24.dp, bottom = 24.dp)) {
        item {
            Header("Geçmiş") { Nav.open(Page.Settings) }
            if (s.planned == 0) Text("İlk antrenmanını bitirince ilk plakan burada durur.", style = Type.body, color = pal.muted) else {
                Text("${s.done}/${s.planned} antrenman", style = Type.big)
                Text("Son 4 haftada yüzde ${s.percent}. " + if (s.perfectWeeks > 0) "Bu haftadan önce ${s.perfectWeeks} haftadır hiç kaçırmadın." else "Eksiksiz bir hafta seriyi başlatır.", Modifier.padding(top = 4.dp), style = Type.meta, color = pal.muted)
            }
            Spacer(Modifier.height(24.dp))
            Row(Modifier.fillMaxWidth()) { for (d in DAYS_SHORT) Text(d, Modifier.weight(1f), style = Type.label, color = pal.muted, textAlign = androidx.compose.ui.text.style.TextAlign.Center) }
            Spacer(Modifier.height(4.dp))
        }
        items(weeks) { w ->
            val m = plus(monday, -7 * w)
            // Ay başlığı haftanın son gününe göre: ay değiştiği satırda yazar.
            val label = monthYear(plus(m, 6).coerceAtMost(today)).takeIf { w == 0 || it != monthYear(plus(m, 13).coerceAtMost(today)) }
            if (label != null) Text(label, Modifier.padding(top = 16.dp, bottom = 8.dp), style = Type.item)
            Row(Modifier.fillMaxWidth()) {
                for (i in 0..6) {
                    val d = plus(m, i); val r = st.history[d]
                    Column(Modifier.weight(1f).clip(CircleShape).then(if (r != null) Modifier.clickable(role = Role.Button) { sheet = d }.semantics { contentDescription = longDate(d) + ", " + r.name } else Modifier).padding(vertical = 4.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                        Box(Modifier.size(40.dp), Alignment.Center) {
                            if (r != null) Plate(r.status, r.color, 40.dp, pr = r.prs > 0)
                            else Text("${date(d).dayOfMonth}", style = Type.meta, color = if (d == today) pal.ink else if (d > today) pal.raised else pal.muted)
                        }
                    }
                }
            }
        }
        item {
            Section("Takviye, son 7 gün")
            for (cr in listOf(true, false)) {
                fun on(d: String) = st.supplements[d]?.let { if (cr) it.creatine else it.protein } == true
                val n = (0..6).count { on(plus(today, -it)) }
                Text(if (cr) "Kreatin, $n gün" else "Protein, $n gün", Modifier.padding(top = 16.dp), style = Type.item)
                Row(Modifier.fillMaxWidth()) {
                    for (i in 6 downTo 0) {
                        val d = plus(today, -i); val x = on(d)
                        Column(Modifier.weight(1f).clip(CircleShape).clickable(role = Role.Checkbox) { take(cr, !x, d) }.semantics { contentDescription = "${longDate(d)}, ${if (x) "alındı" else "alınmadı"}" }.padding(vertical = 8.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                            Box(Modifier.size(30.dp).clip(CircleShape).background(if (x) pal.ink else Color.Transparent).border(2.dp, if (x) pal.ink else pal.raised, CircleShape), Alignment.Center) { if (x) Icon(Icons.check, null, Modifier.size(16.dp), tint = pal.bg) }
                            Text(DAYS_SHORT[weekday(d) - 1], Modifier.padding(top = 4.dp), style = Type.label, color = pal.muted)
                        }
                    }
                }
            }
            if (st.sample) Text("Bunlar örnek veriler. Ayarlardan çıkıp kendi kayıtlarına dönebilirsin.", Modifier.padding(top = 24.dp), style = Type.meta, color = pal.muted)
        }
    }
    sheet?.let { d -> DaySheet(d) { sheet = null } }
}
