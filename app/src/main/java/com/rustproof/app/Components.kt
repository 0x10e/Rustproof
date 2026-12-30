package com.rustproof.app

import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.foundation.*
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.gestures.waitForUpOrCancellation
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.text.TextAutoSize
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.clipRect
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.scale
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.onClick
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.TextRange
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.TextFieldValue
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

@Composable
fun Btn(text: String, onClick: () -> Unit, modifier: Modifier = Modifier, primary: Boolean = true, icon: ImageVector? = null, height: Dp = 56.dp, enabled: Boolean = true) {
    val src = remember { MutableInteractionSource() }
    val down by src.collectIsPressedAsState()
    val s by animateFloatAsState(if (down) .97f else 1f, spring(stiffness = 900f), label = "bas")
    val p = pal
    Row(
        modifier.scale(s).heightIn(min = height).clip(RoundedCornerShape(12.dp)).background(if (primary) p.ink else p.surface)
            .clickable(src, ripple(), enabled, role = Role.Button, onClick = onClick).padding(horizontal = 16.dp, vertical = 8.dp),
        horizontalArrangement = Arrangement.Center, verticalAlignment = Alignment.CenterVertically,
    ) {
        val c = (if (primary) p.bg else p.ink).copy(alpha = if (enabled) 1f else .4f)
        if (icon != null) { Icon(icon, null, Modifier.size(22.dp), tint = c); Spacer(Modifier.width(8.dp)) }
        Text(text, style = Type.item, color = c, textAlign = TextAlign.Center)
    }
}

@Composable
fun TextBtn(text: String, modifier: Modifier = Modifier, color: Color = pal.ink, onClick: () -> Unit) =
    Box(modifier.heightIn(min = 48.dp).clip(RoundedCornerShape(12.dp)).clickable(role = Role.Button, onClick = onClick).padding(horizontal = 16.dp), Alignment.Center) { Text(text, style = Type.item, color = color, textAlign = TextAlign.Center) }

@Composable
fun IconBtn(icon: ImageVector, label: String, modifier: Modifier = Modifier, tint: Color = pal.ink, enabled: Boolean = true, onClick: () -> Unit) =
    Box(modifier.size(48.dp).clip(CircleShape).clickable(enabled = enabled, role = Role.Button, onClickLabel = label, onClick = onClick).semantics { contentDescription = label }, Alignment.Center) {
        Icon(icon, null, tint = tint.copy(alpha = if (enabled) 1f else .3f))
    }

/** Ana sekmelerin başlığı. */
@Composable
fun Header(title: String, sub: String? = null, onSettings: (() -> Unit)? = null) = Row(Modifier.fillMaxWidth().padding(top = 16.dp, bottom = 16.dp), verticalAlignment = Alignment.CenterVertically) {
    Column(Modifier.weight(1f)) {
        if (sub != null) Text(sub, style = Type.meta, color = pal.muted)
        Text(title, style = Type.title)
    }
    if (onSettings != null) IconBtn(Icons.settings, tx("Ayarlar"), Modifier.offset(x = 12.dp), onClick = onSettings)
}

/** Üstüne açılan sayfaların çubuğu. */
@Composable
fun PageBar(title: String, onBack: () -> Unit, action: @Composable () -> Unit = {}) = Row(Modifier.fillMaxWidth().height(64.dp).padding(horizontal = 12.dp), verticalAlignment = Alignment.CenterVertically) {
    IconBtn(Icons.back, tx("Geri"), onClick = onBack)
    Text(title, Modifier.weight(1f).padding(horizontal = 4.dp), style = Type.head, maxLines = 1, overflow = TextOverflow.Ellipsis)
    action()
}

@Composable
fun Section(text: String) = Text(text, Modifier.padding(top = 32.dp, bottom = 8.dp), style = Type.head)

@Composable
fun Line() = Box(Modifier.fillMaxWidth().height(1.dp).background(pal.line))

@Composable
fun ListRow(title: String, sub: String? = null, value: String? = null, modifier: Modifier = Modifier, lead: (@Composable () -> Unit)? = null, trail: (@Composable () -> Unit)? = null, onClick: (() -> Unit)? = null) = Row(
    modifier.fillMaxWidth().then(if (onClick != null) Modifier.clickable(role = Role.Button, onClick = onClick) else Modifier).heightIn(min = 64.dp).padding(vertical = 8.dp),
    verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(16.dp),
) {
    lead?.invoke()
    Column(Modifier.weight(1f)) {
        Text(title, style = Type.item)
        if (!sub.isNullOrEmpty()) Text(sub, style = Type.meta, color = pal.muted)
    }
    if (value != null) Text(value, style = Type.item, color = pal.ink)
    trail?.invoke()
}

@Composable
fun Toggle(on: Boolean, label: String, onChange: (Boolean) -> Unit) = Switch(on, { Fx.step(); onChange(it) }, Modifier.semantics { contentDescription = label },
    colors = SwitchDefaults.colors(checkedTrackColor = pal.ink, checkedThumbColor = pal.bg, uncheckedTrackColor = pal.surface, uncheckedThumbColor = pal.muted, uncheckedBorderColor = pal.muted))

@Composable
fun <T> Segments(options: List<Pair<T, String>>, selected: T?, modifier: Modifier = Modifier, onSelect: (T) -> Unit) {
    // Seçili kutu yer değiştirirken kayar.
    val i = options.indexOfFirst { it.first == selected }
    val at by animateFloatAsState(i.coerceAtLeast(0).toFloat(), spring(.85f, 500f), label = "secim"); val ink = if (i < 0) Color.Transparent else pal.ink
    Row(modifier.fillMaxWidth().clip(RoundedCornerShape(12.dp)).background(pal.surface).padding(4.dp).drawBehind {
        val w = size.width / options.size; drawRoundRect(ink, Offset(w * at, 0f), Size(w, size.height), CornerRadius(8.dp.toPx()))
    }) {
    for ((v, l) in options) {
        val on = v == selected
        val c by animateColorAsState(if (on) pal.bg else pal.ink, tween(200), label = "yazi")
        Box(Modifier.weight(1f).heightIn(min = 44.dp).clip(RoundedCornerShape(8.dp)).selectableItem(on) { onSelect(v) }.padding(4.dp), Alignment.Center) {
            // Büyük yazıda tek kelime ortasından bölünmesin, sığana kadar küçülsün.
            Text(l, style = Type.item.copy(fontSize = Type.meta.fontSize), color = c, textAlign = TextAlign.Center, maxLines = if (' ' in l) 3 else 1, autoSize = TextAutoSize.StepBased(9.sp, Type.meta.fontSize, .5.sp))
        }
    }
    }
}
private fun Modifier.selectableItem(on: Boolean, f: () -> Unit) = this.then(Modifier.clickable(role = Role.Tab, onClick = f)).semantics { this[androidx.compose.ui.semantics.SemanticsProperties.Selected] = on }

/** Basılı tutunca hızlanan artı eksi düğmesi. */
@Composable
fun RepeatBtn(icon: ImageVector, label: String, modifier: Modifier = Modifier, onStep: () -> Unit) {
    val step by rememberUpdatedState(onStep)
    var down by remember { mutableStateOf(false) }
    Box(modifier.size(56.dp).clip(RoundedCornerShape(12.dp)).background(if (down) pal.raised else Color.Transparent).semantics { contentDescription = label; role = Role.Button; onClick { step(); true } }.pointerInput(Unit) {
        coroutineScope {
            awaitEachGesture {
                awaitFirstDown(); down = true; step()
                val job = launch { delay(420); var wait = 150L; while (true) { step(); delay(wait); wait = (wait * .88).toLong().coerceAtLeast(45) } }
                waitForUpOrCancellation(); job.cancel(); down = false
            }
        }
    }, Alignment.Center) { Icon(icon, null) }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun Sheet(onClose: () -> Unit, content: @Composable ColumnScope.() -> Unit) = ModalBottomSheet(
    onDismissRequest = onClose, sheetState = rememberModalBottomSheetState(skipPartiallyExpanded = true), containerColor = pal.bg, contentColor = pal.ink,
    shape = RoundedCornerShape(topStart = 24.dp, topEnd = 24.dp), scrimColor = Color.Black.copy(alpha = if (pal.dark) .7f else .45f),
    dragHandle = {
        // Üst kenar çizgisi: siyah temada pencere arkadaki sayfadan ayrılsın.
        val edge = pal.line
        Box(Modifier.fillMaxWidth().drawBehind {
            val w = 1.dp.toPx(); val r = 24.dp.toPx()
            clipRect { drawRoundRect(edge, Offset(w / 2, w / 2), Size(size.width - w, size.height + r * 2), CornerRadius(r, r), style = Stroke(w)) }
        }, Alignment.Center) { Box(Modifier.padding(vertical = 16.dp).size(36.dp, 4.dp).clip(CircleShape).background(pal.raised)) }
    },
) { Column(Modifier.fillMaxWidth().padding(horizontal = 24.dp).padding(bottom = 24.dp), content = content) }

/** Sayı girişi: kilo, tekrar, set, süre. Hepsi aynı ekran. */
@Composable
fun NumberSheet(title: String, value: Double?, unit: String, decimals: Boolean, max: Double = 999.0, min: Double = 0.0, bar: Boolean = false, onClose: () -> Unit, onDone: (Double) -> Unit) {
    var t by remember { val s = value?.let { num(it).replace(if (Lang.en) "," else ".", "") } ?: ""; mutableStateOf(TextFieldValue(s, TextRange(0, s.length))) }
    val v = t.text.replace(',', '.').toDoubleOrNull()?.takeIf { it in min..max }
    val focus = remember { FocusRequester() }
    fun save() { if (v != null) { onDone(v); onClose() } }
    Sheet(onClose) {
        Text(title, style = Type.head)
        Row(Modifier.fillMaxWidth().padding(vertical = 24.dp), Arrangement.Center, Alignment.Bottom) {
            BasicTextField(t, { n -> if (n.text.length <= 6 && n.text.all { it.isDigit() || (decimals && it in ",.") }) t = n }, Modifier.width(IntrinsicSize.Min).widthIn(min = 40.dp).focusRequester(focus).semantics { contentDescription = title },
                textStyle = Type.number(56).copy(color = pal.ink, textAlign = TextAlign.End), singleLine = true, cursorBrush = SolidColor(pal.ink),
                keyboardOptions = KeyboardOptions(keyboardType = if (decimals) KeyboardType.Decimal else KeyboardType.Number, imeAction = ImeAction.Done), keyboardActions = KeyboardActions { save() })
            Text(unit, Modifier.padding(start = 8.dp, bottom = 8.dp), style = Type.head, color = pal.muted)
        }
        if (bar && v != null && v >= 20) {
            val side = platesPerSide(v)
            if (side != null) {
                if (side.isNotEmpty()) BarSide(side)
                Text(if (side.isEmpty()) tx("Boş bar, 20 kg.") else tx("Her yana {0} kg tak.", side.joinToString(" + ") { num(it) }), Modifier.padding(top = 8.dp, bottom = 16.dp), style = Type.meta, color = pal.muted)
            }
        }
        Btn(tx("Tamam"), ::save, Modifier.fillMaxWidth(), enabled = v != null)
    }
    LaunchedEffect(Unit) { delay(120); runCatching { focus.requestFocus() } }
}

@Composable
fun Field(value: String, label: String, modifier: Modifier = Modifier, max: Int = 40, onChange: (String) -> Unit) = BasicTextField(value, { if (it.length <= max) onChange(it) },
    modifier.fillMaxWidth().semantics { contentDescription = label }, textStyle = Type.item.copy(color = pal.ink), singleLine = true, cursorBrush = SolidColor(pal.ink),
    keyboardOptions = KeyboardOptions(imeAction = ImeAction.Done),
    decorationBox = { inner ->
        Box(Modifier.heightIn(min = 52.dp).clip(RoundedCornerShape(12.dp)).background(pal.surface).padding(horizontal = 16.dp), Alignment.CenterStart) {
            if (value.isEmpty()) Text(label, style = Type.body, color = pal.muted)
            inner()
        }
    })

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun TimeSheet(title: String, value: String, onClose: () -> Unit, onDone: (String) -> Unit) {
    val (h, m) = value.split(":").map { it.toInt() }
    val st = rememberTimePickerState(h, m, true)
    Sheet(onClose) {
        Text(title, style = Type.head)
        Box(Modifier.fillMaxWidth().padding(vertical = 24.dp), Alignment.Center) {
            TimePicker(st)
        }
        Btn(tx("Kaydet"), { onDone("%02d:%02d".format(java.util.Locale.ROOT, st.hour, st.minute)); onClose() }, Modifier.fillMaxWidth())
    }
}
