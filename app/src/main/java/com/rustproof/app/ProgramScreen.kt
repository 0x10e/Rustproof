package com.rustproof.app

import androidx.compose.animation.AnimatedVisibility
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

@Composable
fun ProgramScreen() {
    val st = Store.state; val p = st.program
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(horizontal = 24.dp).padding(bottom = 24.dp)) {
        Header(tx("Program"), if (p.isEmpty()) tx("Henüz antrenman yok") else tx("Haftada {0} gün, {1} set", p.size, p.values.sumOf { it.setCount })) { Nav.open(Page.Settings) }
        for (w in 1..7) {
            val x = p[w]
            ListRow(dayName(w), x?.title ?: tx("Dinlenme"), x?.let { tx("{0} set", it.setCount) }, Modifier, lead = {
                Box(Modifier.size(40.dp), Alignment.Center) { if (x != null) Plate(Status.DONE, x.color, 40.dp) else Box(Modifier.size(7.dp).clip(CircleShape).background(pal.raised)) }
            }, trail = { Icon(if (x == null) Icons.plus else Icons.chevron, null, Modifier.size(20.dp), tint = pal.muted) }) {
                if (x == null) Store.update { it.copy(program = it.program + (w to blank(p))) }
                Nav.open(Page.EditDay(w))
            }
            if (w < 7) Line()
        }
        Spacer(Modifier.height(16.dp))
        Btn(tx("Program oluştur"), { Nav.open(Page.Start) }, Modifier.fillMaxWidth(), primary = p.isEmpty())
    }
}

/** Boş antrenman, öteki günlerde kullanılmayan renkte. */
fun blank(p: Map<Int, Workout>) = Workout(NEW_DAY, PlateColor.entries.first { c -> p.values.none { it.color == c } || c == PlateColor.BLACK }, emptyList())
const val NEW_DAY = "Antrenman"

@Composable
fun EditDayScreen(w: Int, own: Boolean = false) {
    val live = Store.state.plan(own)[w]; val kept = remember { arrayOf(live) }
    if (live != null) kept[0] = live else LaunchedEffect(Unit) { if (Nav.stack.lastOrNull() == Page.EditDay(w, own)) Nav.back() }
    val plan = kept[0] ?: return // gün silinince sayfa kapanırken son hali görünsün
    var name by remember { mutableStateOf(plan.title) }
    var openEx by remember { mutableStateOf(Nav.fresh) }
    LaunchedEffect(Unit) { Nav.fresh = null }
    fun edit(f: (Workout) -> Workout) = Store.update { s -> s.plan(own)[w]?.let { s.withPlan(own, s.plan(own) + (w to f(it))) } ?: s }
    Column(Modifier.fillMaxSize().systemBarsPadding().imePadding()) {
        PageBar(dayName(w), { Nav.back() }) {
            IconBtn(Icons.trash, tx("Bu günü dinlenme yap")) { val empty = plan.exercises.isEmpty(); Nav.back(); if (!empty || own) Nav.change(tx("{0} dinlenme günü oldu.", dayName(w))) { it.withPlan(own, it.plan(own) - w) } }
        }
        Column(Modifier.weight(1f).verticalScroll(rememberScrollState()).padding(horizontal = 24.dp).padding(bottom = 24.dp)) {
            Field(name, tx("Antrenmanın adı"), max = 24) { name = it; if (it.isNotBlank()) edit { d -> d.copy(name = it.trim()) } }
            Row(Modifier.fillMaxWidth().padding(top = 16.dp, bottom = 8.dp), Arrangement.SpaceBetween) {
                for (c in PlateColor.entries) {
                    val on = c == plan.color
                    Column(Modifier.clip(RoundedCornerShape(12.dp)).background(if (on) pal.surface else Color.Transparent).clickable(role = Role.RadioButton) { Fx.step(); edit { it.copy(color = c) } }.padding(horizontal = 8.dp, vertical = 8.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                        Plate(Status.DONE, c, 40.dp); Spacer(Modifier.height(8.dp))
                        Text(c.ink.label, style = Type.label, color = if (on) pal.ink else pal.muted)
                    }
                }
            }
            Section(tx("Hareketler"))
            if (plan.exercises.isEmpty()) Text(tx("İlk hareketi ekle, plakan dilimlere bölünsün."), Modifier.padding(vertical = 8.dp), style = Type.body, color = pal.muted)
            plan.exercises.forEachIndexed { i, e ->
                key(e.id) { ExerciseRow(e, openEx == e.id, i > 0, i < plan.exercises.lastIndex, { openEx = if (openEx == e.id) null else e.id },
                    onChange = { n -> edit { d -> d.copy(exercises = d.exercises.map { if (it.id == e.id) n else it }) }; Store.update { it.edited(e, n) } },
                    onMove = { by -> edit { d -> d.copy(exercises = d.exercises.toMutableList().apply { add(i + by, removeAt(i)) }) } },
                    onDelete = { Nav.change(tx("{0} silindi.", e.title)) { s -> s.withPlan(own, s.plan(own) + (w to plan.copy(exercises = plan.exercises - e))) } }) }
                Line()
            }
            Spacer(Modifier.height(16.dp))
            Btn(tx("Hareket ekle"), { Nav.open(Page.Pick(w, own)) }, Modifier.fillMaxWidth(), primary = plan.exercises.isEmpty(), icon = Icons.plus)
        }
    }
}

@Composable
private fun ExerciseRow(e: Exercise, open: Boolean, canUp: Boolean, canDown: Boolean, onToggle: () -> Unit, onChange: (Exercise) -> Unit, onMove: (Int) -> Unit, onDelete: () -> Unit) {
    var num by remember { mutableStateOf<String?>(null) }
    val unit = Library.unit(e.name); val info = Library.indexOf(e.name)
    Column {
        ListRow(e.title, tx("{0} set, {1}", e.sets, load(e.kg, e.reps, e.name)), trail = { Icon(if (open) Icons.up else Icons.down, null, Modifier.size(20.dp), tint = pal.muted) }, onClick = onToggle)
        AnimatedVisibility(open) {
            Column(Modifier.padding(bottom = 16.dp)) {
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Pill("${e.sets}", tx("set"), Modifier.weight(1f)) { num = "sets" }
                    Pill("${e.reps}", tx(unit), Modifier.weight(1f)) { num = "reps" }
                    Pill(num(e.kg), "kg", Modifier.weight(1f)) { num = "kg" }
                }
                Row(Modifier.fillMaxWidth().padding(top = 4.dp), verticalAlignment = Alignment.CenterVertically) {
                    IconBtn(Icons.up, tx("Yukarı taşı"), enabled = canUp) { onMove(-1) }
                    IconBtn(Icons.down, tx("Aşağı taşı"), enabled = canDown) { onMove(1) }
                    Spacer(Modifier.weight(1f))
                    if (info >= 0) TextBtn(tx("Nasıl yapılır")) { Nav.open(Page.Info(info)) }
                    TextBtn(tx("Sil"), color = pal.rust, onClick = onDelete)
                }
            }
        }
    }
    when (num) {
        "sets" -> NumberSheet(e.title, e.sets.toDouble(), tx("set"), false, 12.0, 1.0, onClose = { num = null }) { onChange(e.copy(sets = it.toInt())) }
        "reps" -> NumberSheet(e.title, e.reps.toDouble(), tx(unit), false, 600.0, 1.0, onClose = { num = null }) { onChange(e.copy(reps = it.toInt())) }
        "kg" -> NumberSheet(e.title, e.kg, "kg", true, bar = usesBar(e.name), onClose = { num = null }) { onChange(e.copy(kg = it)) }
    }
}

@Composable
private fun Pill(v: String, u: String, modifier: Modifier, onClick: () -> Unit) = Column(modifier.clip(RoundedCornerShape(12.dp)).border(1.dp, pal.raised, RoundedCornerShape(12.dp)).clickable(role = Role.Button, onClickLabel = tx("Değiştir"), onClick = onClick).padding(vertical = 8.dp).semantics(true) { contentDescription = "$v $u" }, horizontalAlignment = Alignment.CenterHorizontally) {
    Text(v, style = Type.number(22)); Text(u, style = Type.label, color = pal.muted)
}
