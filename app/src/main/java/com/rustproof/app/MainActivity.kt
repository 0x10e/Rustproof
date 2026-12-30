package com.rustproof.app

import android.content.Intent
import android.content.res.Resources
import android.graphics.Color as AColor
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.BackHandler
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.animation.*
import androidx.compose.animation.core.CubicBezierEasing
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.unit.Density
import androidx.compose.runtime.saveable.rememberSaveableStateHolder
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.SemanticsProperties
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.delay
import java.time.Duration
import java.time.Instant

enum class Tab(private val tr: String) { TODAY("Bugün"), PROGRAM("Program"), MOVES("Hareketler"), PROGRESS("Gelişim"), HISTORY("Geçmiş"); val label get() = tx(tr) }
sealed interface Page {
    data object Workout : Page
    data class Finish(val day: String, val before: AppState, val cleaned: Boolean) : Page
    data object Settings : Page
    data object Reminders : Page
    /** Program oluşturma: nereden başlanacağı, türler, sorular, yazı ya da fotoğraf, önizleme. */
    data object Start : Page
    data object Types : Page
    data class Setup(val split: String?) : Page
    data object Paste : Page
    data object Preview : Page
    data object Own : Page
    /** own: kullanılan program değil, kurulmakta olan. */
    data class EditDay(val weekday: Int, val own: Boolean = false) : Page
    /** Bir güne eklemek için kütüphane. */
    data class Pick(val weekday: Int, val own: Boolean = false) : Page
    /** Hareketin nasıl yapıldığı. weekday sıfır değilse alttaki düğme doğrudan o güne ekler. */
    data class Info(val index: Int, val weekday: Int = 0, val own: Boolean = false) : Page
}
private val Page?.key get() = when (this) { null -> "tabs"; is Page.Finish -> "Finish"; else -> toString() }
/** Aşağıdan yukarı açılanlar: antrenman akışı. Ötekiler yandan gelir. */
private val Page?.rises get() = this == Page.Workout || this is Page.Finish
private data class Spot(val page: Page?, val depth: Int)
private val Soft = CubicBezierEasing(.2f, .8f, .2f, 1f)
class Toast(val text: String, val undo: AppState?)

/** Gezinme ve geri alma. Tek kişilik, tek pencereli uygulama için kütüphane gerekmiyor. */
object Nav {
    var tab by mutableStateOf(Tab.TODAY)
    val stack = mutableStateListOf<Page>()
    var toast by mutableStateOf<Toast?>(null)
    var askWeight by mutableStateOf(false)
    /** Yeni eklenen hareket: gün düzenleme ekranı onu açık gösterir. */
    var fresh: String? = null
    /** Kullanılmayı bekleyen program. */
    var draft by mutableStateOf<Draft?>(null)

    fun open(p: Page) { if (stack.lastOrNull() != p) stack += p }
    fun back() {
        val p = stack.removeLastOrNull() as? Page.EditDay ?: return
        // Bakılıp hareket eklenmeden çıkılan gün dinlenme günü olarak kalır.
        if (!p.own && Store.state.program[p.weekday]?.exercises?.isEmpty() == true) Store.update { it.copy(program = it.program - p.weekday) }
    }
    fun say(text: String, undo: AppState? = null) { toast = Toast(text, undo) }
    /** Değişikliği yapar ve altta "Geri al" gösterir. */
    fun change(text: String, f: (AppState) -> AppState) { val before = Store.state; Store.update(f); say(text, before) }

    fun go(where: String?) {
        val st = Store.state; val today = Store.today
        when (where) {
            "start" -> { Reminders.started(App.ctx); if (st.openOn(today)) Store.update { it.startToday() }; go("workout") }
            "workout" -> { tab = Tab.TODAY; stack.clear(); if (st.active != null || st.openOn(today)) stack += Page.Workout }
            "short" -> { Reminders.started(App.ctx); stack.clear(); tab = Tab.TODAY; if (st.openOn(today)) { Store.update { if (st.sets(today).none { x -> x.done }) it.startShort(today) else it.startToday() }; stack += Page.Workout } }
            "recover" -> { stack.clear(); tab = Tab.TODAY; if (st.rusty(today) != null) { Reminders.cancel(App.ctx, Kind.RUST); Store.update { it.recover(today) }; stack += Page.Workout } }
            "weight" -> { Reminders.cancel(App.ctx, Kind.WEIGH); stack.clear(); tab = Tab.PROGRESS; askWeight = true }
            "today" -> { stack.clear(); tab = Tab.TODAY }
        }
    }
}

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        opening()
        if (savedInstanceState == null) Nav.go(intent.getStringExtra("go"))
        setContent {
            val st = Store.state
            RustproofTheme(st.settings.theme) {
                val dark = pal.dark
                LaunchedEffect(st.settings.theme) { openingTheme(st.settings.theme) }
                LaunchedEffect(dark) {
                    val style = if (dark) SystemBarStyle.dark(AColor.TRANSPARENT) else SystemBarStyle.light(AColor.TRANSPARENT, AColor.TRANSPARENT)
                    enableEdgeToEdge(style, style)
                }
                LaunchedEffect(Unit) { while (true) { delay(20_000); Store.refreshDay() } }
                Box(Modifier.fillMaxSize().background(pal.bg)) { Shell(); OpeningLogo() }
            }
        }
    }

    /** Açılış animasyonu bitmeden perde kalkmaz; sonra aynı logoyu uygulama çizer ve Bugün'deki plakaya indirir. */
    private fun opening() { Opening.icon = null; splashScreen.setOnExitAnimationListener { v ->
        val start = v.iconAnimationStart; val whole = v.iconAnimationDuration
        val left = if (start == null || whole == null) 0L else (whole.toMillis() - Duration.between(start, Instant.now()).toMillis()).coerceIn(0, whole.toMillis())
        v.postDelayed({
            val i = v.iconView
            if (i == null) { v.animate().setDuration(240).alpha(0f).withEndAction { v.remove() }; return@postDelayed }
            // Sistem 288 dp'lik çizimi 192 dp'lik bir görünümün ortasına taşırarak koyar. Önce perdenin zemini, sonra logosu kalkar ki arada boş kare görünmesin.
            val at = IntArray(2).also { i.getLocationInWindow(it) }
            Opening.start(Rect(Offset(at[0] + i.width / 2f, at[1] + i.height / 2f), i.width * .75f), { v.setBackgroundColor(AColor.TRANSPARENT) }, { v.remove() })
        }, left)
    } }

    /** Uygulamanın teması telefonunkinden farklıysa bir sonraki açılış da o renkte olur. */
    private fun openingTheme(mode: ThemeMode) = splashScreen.setSplashScreenTheme(when (mode) {
        ThemeMode.LIGHT -> R.style.OpeningLight; ThemeMode.DARK -> R.style.OpeningDark; ThemeMode.SYSTEM -> Resources.ID_NULL
    })

    override fun onNewIntent(intent: Intent) { super.onNewIntent(intent); Nav.go(intent.getStringExtra("go")) }
    override fun onStart() { super.onStart(); Reminders.visible = true; Store.refreshDay(); Reminders.schedule(this); Update.auto() }
    override fun onStop() { super.onStop(); Reminders.visible = false }
}

@Composable
private fun Shell() {
    BackHandler(Nav.stack.isNotEmpty()) { Nav.back() }
    BackHandler(Nav.stack.isEmpty() && Nav.tab != Tab.TODAY) { Nav.tab = Tab.TODAY }
    Box(Modifier.fillMaxSize()) {
        val keep = rememberSaveableStateHolder()
        val spot = Spot(Nav.stack.lastOrNull(), Nav.stack.size)
        // Kapanan sayfanın hali unutulur, altta duranların kaydırması ve araması yerinde kalır.
        val open = remember { mutableSetOf<String>() }
        LaunchedEffect(spot.page, spot.depth) {
            val now = Nav.stack.map { it.key }.toSet()
            (open - now).forEach { keep.removeState(it) }; open.clear(); open += now
        }
        AnimatedContent(spot, transitionSpec = {
            val back = targetState.depth < initialState.depth
            if (targetState.page.rises || (back && initialState.page.rises)) {
                if (back) (fadeIn(tween(200)) togetherWith (slideOutVertically(tween(280, easing = Soft)) { it / 8 } + fadeOut(tween(200)))).apply { targetContentZIndex = targetState.depth.toFloat() }
                else (slideInVertically(tween(360, easing = Soft)) { it / 8 } + fadeIn(tween(200)) togetherWith fadeOut(tween(200, 100))).apply { targetContentZIndex = targetState.depth.toFloat() }
            } else if (back) (slideInHorizontally(tween(340, easing = Soft)) { -it / 8 } togetherWith (slideOutHorizontally(tween(300, easing = Soft)) { it / 2 } + fadeOut(tween(220)))).apply { targetContentZIndex = targetState.depth.toFloat() }
            else (slideInHorizontally(tween(360, easing = Soft)) { it / 2 } + fadeIn(tween(160)) togetherWith slideOutHorizontally(tween(360, easing = Soft)) { -it / 8 }).apply { targetContentZIndex = targetState.depth.toFloat() }
        }, contentKey = { it.page.key }, label = "sayfa") { (page) ->
            keep.SaveableStateProvider(page.key) {
            Box(Modifier.fillMaxSize().background(pal.bg)) {
                when (page) {
                    null -> if (Store.state.onboarded) Tabs() else Onboarding()
                    Page.Workout -> WorkoutScreen()
                    is Page.Finish -> FinishScreen(page)
                    Page.Settings -> SettingsScreen()
                    Page.Reminders -> RemindersScreen()
                    Page.Start -> StartScreen()
                    Page.Types -> TypesScreen()
                    is Page.Setup -> SetupScreen(page.split)
                    Page.Paste -> PasteScreen()
                    Page.Preview -> PreviewScreen()
                    Page.Own -> OwnScreen()
                    is Page.EditDay -> EditDayScreen(page.weekday, page.own)
                    is Page.Pick -> PickScreen(page.weekday, page.own)
                    is Page.Info -> InfoScreen(page.index, page.weekday, page.own)
                }
            }
            }
        }
        val bottom = when (Nav.stack.lastOrNull()) { null, is Page.Info, is Page.Pick, is Page.Setup, Page.Paste, Page.Preview, Page.Own -> 88.dp; else -> 16.dp }
        AnimatedVisibility(Nav.toast != null, Modifier.align(Alignment.BottomCenter).navigationBarsPadding().imePadding().padding(start = 24.dp, end = 24.dp, bottom = bottom), enter = slideInVertically { it / 2 } + fadeIn(), exit = fadeOut()) {
            var last by remember { mutableStateOf(Nav.toast) }
            Nav.toast?.let { last = it }
            last?.let { t ->
                Row(Modifier.fillMaxWidth().heightIn(min = 56.dp).clip(RoundedCornerShape(12.dp)).background(pal.ink).padding(start = 16.dp, end = 8.dp).semantics { liveRegion = LiveRegionMode.Polite }, verticalAlignment = Alignment.CenterVertically) {
                    Text(t.text, Modifier.weight(1f).padding(vertical = 8.dp), style = Type.meta, color = pal.bg)
                    if (t.undo != null) TextBtn(tx("Geri al"), color = pal.bg) { Store.update { t.undo }; Fx.undo(); Nav.toast = null }
                }
            }
        }
        LaunchedEffect(Nav.toast) { if (Nav.toast != null) { delay(5000); Nav.toast = null } }
    }
}

@Composable
private fun Tabs() = Column(Modifier.fillMaxSize()) {
    val keep = rememberSaveableStateHolder()
    // Sekmeler yan yana dizili gibi: hangi yöndeysen ekran o yönden gelir.
    AnimatedContent(Nav.tab, Modifier.weight(1f).fillMaxWidth().statusBarsPadding(), transitionSpec = {
        val d = if (targetState > initialState) 1 else -1
        (slideInHorizontally(tween(340, easing = Soft)) { d * it / 4 } + fadeIn(tween(220, 60))) togetherWith (slideOutHorizontally(tween(340, easing = Soft)) { -d * it / 4 } + fadeOut(tween(140)))
    }, label = "sekme") { t ->
        keep.SaveableStateProvider(t.name) { Box(Modifier.fillMaxSize()) {
            when (t) { Tab.TODAY -> TodayScreen(); Tab.PROGRAM -> ProgramScreen(); Tab.MOVES -> MovesScreen(); Tab.PROGRESS -> ProgressScreen(); Tab.HISTORY -> HistoryScreen() }
        } }
    }
    Line()
    val at by animateFloatAsState(Nav.tab.ordinal.toFloat(), spring(.85f, 420f), label = "gosterge"); val mark = pal.surface
    val den = LocalDensity.current // beş etiket yan yana sığsın diye büyük yazı ayarı burada sınırlı
    CompositionLocalProvider(LocalDensity provides Density(den.density, den.fontScale.coerceAtMost(1.15f))) { Row(Modifier.fillMaxWidth().background(pal.bg).navigationBarsPadding().height(76.dp).padding(8.dp).drawBehind {
        val w = size.width / Tab.entries.size; drawRoundRect(mark, Offset(w * at, 0f), Size(w, size.height), CornerRadius(12.dp.toPx()))
    }, verticalAlignment = Alignment.CenterVertically) {
        for (t in Tab.entries) {
            val on = t == Nav.tab
            Column(Modifier.weight(1f).clip(RoundedCornerShape(12.dp)).clickable(role = Role.Tab) { Nav.tab = t }.semantics { this[SemanticsProperties.Selected] = on }.padding(vertical = 8.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                Icon(when (t) { Tab.TODAY -> Icons.today; Tab.PROGRAM -> Icons.program; Tab.MOVES -> Icons.moves; Tab.PROGRESS -> Icons.progress; Tab.HISTORY -> Icons.history }, null, tint = if (on) pal.ink else pal.muted)
                Spacer(Modifier.height(4.dp))
                Text(t.label, style = Type.label, maxLines = 1, softWrap = false, color = if (on) pal.ink else pal.muted)
            }
        }
    } }
}
