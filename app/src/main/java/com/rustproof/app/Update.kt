package com.rustproof.app

import android.content.Context
import android.content.Intent
import android.content.pm.ApplicationInfo
import android.content.pm.PackageInfo
import android.content.pm.PackageManager
import android.util.Log
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.unit.dp
import androidx.core.content.FileProvider
import androidx.core.content.edit
import kotlinx.coroutines.*
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.security.MessageDigest

/**
 * Yeni sürüm denetimi. Uygulamanın internete çıktığı tek yer burası: günde en çok bir kez GitHub'daki son sürümün numarasına bakar, hiçbir kayıt göndermez.
 * İndirme yalnızca kullanıcı isteyince başlar. Dosyanın özeti, paket adı ve imzası tutmuyorsa kurulmaz.
 */
object Update {
    const val REPO = "0x10e/Rustproof"
    private const val DAY = 24 * 3_600_000L

    @Serializable class Asset(val name: String, val size: Long = 0, val digest: String? = null, @SerialName("browser_download_url") val url: String)
    @Serializable class Release(@SerialName("tag_name") val tag: String, val body: String? = null, val draft: Boolean = false, val prerelease: Boolean = false, val assets: List<Asset> = emptyList()) {
        val version get() = tag.removePrefix("v")
        val apk get() = assets.firstOrNull { it.name.endsWith(".apk") }
    }
    sealed interface State {
        data object None : State
        class Found(val r: Release) : State
        class Loading(val r: Release, val done: Float) : State
        class Failed(val r: Release, val why: String) : State
    }

    var state by mutableStateOf<State>(State.None)
        private set
    /** Elle denetim sürüyor. */
    var asking by mutableStateOf(false)
        private set
    private val json = Json { ignoreUnknownKeys = true }
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main)
    private val prefs get() = App.ctx.getSharedPreferences("guncelleme", Context.MODE_PRIVATE)
    // Bayraklı yeni çağrılar Android 13 ile geldi, uygulama 12'de de çalışıyor.
    private fun mine(flags: Int = 0): PackageInfo = App.ctx.packageManager.getPackageInfo(App.ctx.packageName, flags)
    val version: String by lazy { mine().versionName.orEmpty() }

    /** "1.10" > "1.9". Sayı olmayan ekler sayılmaz. */
    fun newer(a: String, b: String): Boolean {
        fun n(s: String) = s.removePrefix("v").split('.').map { p -> p.takeWhile { it.isDigit() }.toIntOrNull() ?: 0 }
        val x = n(a); val y = n(b)
        for (i in 0 until maxOf(x.size, y.size)) { val d = (x.getOrElse(i) { 0 }).compareTo(y.getOrElse(i) { 0 }); if (d != 0) return d > 0 }
        return false
    }
    /** Yanıttaki sürüm kurulabilir ve daha yeniyse döner. Özeti olmayan ya da başka yerden gelen dosya sayılmaz. */
    fun parse(text: String, now: String): Release? = runCatching { json.decodeFromString(Release.serializer(), text) }.getOrNull()?.takeIf { r ->
        val a = r.apk
        !r.draft && !r.prerelease && newer(r.version, now) && a != null && a.digest?.startsWith("sha256:") == true && a.url.startsWith("https://github.com/$REPO/releases/download/")
    }

    /** Sürüm notunun ilk üç maddesi. Notta önce Türkçe, sonra "English" başlığı altında İngilizcesi durur. */
    fun news(body: String): List<String> {
        val all = body.lines().map { it.trim() }; val at = all.indexOfFirst { it.trimStart('#', ' ').trim('*', ':') == "English" }
        val part = if (at < 0) all else if (Lang.en) all.drop(at) else all.take(at)
        return part.filter { it.startsWith("- ") }.take(3)
    }

    /** Ekran her açıldığında çağrılır. Geliştirme sürümü kendiliğinden denetlemez. */
    fun auto() {
        if (!Store.state.settings.updates || App.ctx.applicationInfo.flags and ApplicationInfo.FLAG_DEBUGGABLE != 0) return
        val now = System.currentTimeMillis(); val p = prefs
        if (state is State.None && now > p.getLong("sus", 0)) p.getString("son", null)?.let { parse(it, version) }?.let { state = State.Found(it) }
        if (now - p.getLong("bakildi", 0) !in 0 until DAY) check(false)
    }
    fun ask() = check(true)

    private fun check(loud: Boolean) {
        if (asking || state is State.Loading) return
        asking = loud
        scope.launch {
            val text = withContext(Dispatchers.IO) { runCatching { latest() } }; asking = false
            text.onFailure { Log.i("Rustproof", "Sürüm denetlenemedi: ${it.message}"); if (loud) Nav.say(tx("Denetlenemedi. İnternet bağlantını kontrol et.")) }
            text.onSuccess { t ->
                prefs.edit { putLong("bakildi", System.currentTimeMillis()); putString("son", t) }
                val r = parse(t, version)
                if (r != null) { if (loud || System.currentTimeMillis() > prefs.getLong("sus", 0)) state = State.Found(r) } else { state = State.None; if (loud) Nav.say(tx("En yeni sürümü kullanıyorsun.")) }
            }
        }
    }
    /** Hiç sürüm yayımlanmamışsa GitHub 404 döner; bu hata değil. */
    private fun latest(): String = open("https://api.github.com/repos/$REPO/releases/latest").run {
        try { if (responseCode == 404) "{}" else { check(responseCode == 200) { "yanıt $responseCode" }; inputStream.use { it.readBytes().decodeToString() } } } finally { disconnect() }
    }
    private fun open(url: String) = (URL(url).openConnection() as HttpURLConnection).apply { connectTimeout = 10_000; readTimeout = 20_000; setRequestProperty("User-Agent", "Rustproof"); setRequestProperty("Accept", "application/vnd.github+json, */*") }

    fun later() { prefs.edit { putLong("sus", System.currentTimeMillis() + DAY) }; state = State.None }

    fun install(ctx: Context, r: Release) {
        if (state is State.Loading) return
        state = State.Loading(r, 0f)
        scope.launch {
            val f = withContext(Dispatchers.IO) { runCatching { fetch(r) } }
            f.onFailure { Log.w("Rustproof", "Güncelleme inmedi", it); state = State.Failed(r, (it as? Refused)?.message ?: tx("İndirilemedi. Bağlantını kontrol edip yeniden dene.")) }
            f.onSuccess {
                state = State.Found(r)
                runCatching { ctx.startActivity(Intent(Intent.ACTION_VIEW).setDataAndType(FileProvider.getUriForFile(ctx, "com.rustproof.app.files", it), "application/vnd.android.package-archive").addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_ACTIVITY_NEW_TASK)) }
                    .onFailure { state = State.Failed(r, tx("Kurucu açılamadı.")) }
            }
        }
    }
    class Refused(why: String) : Exception(why)

    private fun fetch(r: Release): File {
        val a = r.apk!!; val want = a.digest!!.removePrefix("sha256:").lowercase(); val dir = File(App.ctx.cacheDir, "guncelleme").apply { mkdirs() }
        val f = File(dir, "Rustproof.apk")
        if (!f.exists() || sha(f) != want) {
            dir.listFiles()?.forEach { it.delete() }; val part = File(dir, "inen"); val con = open(a.url)
            try {
                check(con.responseCode == 200) { "yanıt ${con.responseCode}" }; val all = con.contentLengthLong.takeIf { it > 0 } ?: a.size; var got = 0L; var shown = 0f
                con.inputStream.use { i -> part.outputStream().use { o -> val b = ByteArray(64 * 1024); while (true) { val n = i.read(b); if (n < 0) break; o.write(b, 0, n); got += n; val q = got / all.coerceAtLeast(1).toFloat(); if (q - shown > .01f) { shown = q; scope.launch { if (state is State.Loading) state = State.Loading(r, q.coerceAtMost(1f)) } } } } }
            } finally { con.disconnect() }
            if (sha(part) != want) { part.delete(); throw Refused(tx("İnen dosya bozuk çıktı. Yeniden dene.")) }
            check(part.renameTo(f))
        }
        verify(f); return f
    }
    fun sha(f: File): String { val d = MessageDigest.getInstance("SHA-256"); f.inputStream().use { i -> val b = ByteArray(64 * 1024); while (true) { val n = i.read(b); if (n < 0) break; d.update(b, 0, n) } }; return d.digest().joinToString("") { "%02x".format(it) } }

    /** Paket adı ve imza bu uygulamanınkiyle aynı, sürüm kodu daha büyük olmalı. */
    fun verify(f: File) {
        val flag = PackageManager.GET_SIGNING_CERTIFICATES; val me = mine(flag)
        val it = App.ctx.packageManager.getPackageArchiveInfo(f.path, flag)
        fun keys(p: PackageInfo?) = p?.signingInfo?.apkContentsSigners?.map { s -> s.toCharsString() }?.toSet().orEmpty()
        if (it == null || it.packageName != me.packageName || keys(it).isEmpty() || keys(it) != keys(me)) { f.delete(); throw Refused(tx("Dosyanın imzası tutmuyor, kurulmadı.")) }
        if (it.longVersionCode <= me.longVersionCode) { f.delete(); throw Refused(tx("Bu sürüm zaten kurulu.")) }
    }
}

/** Bugün ekranının üstünde, yalnızca yeni sürüm varken çıkar. */
@Composable
fun UpdateCard() {
    val s = Update.state; if (s is Update.State.None) return
    val ctx = androidx.compose.ui.platform.LocalContext.current; val r = when (s) { is Update.State.Found -> s.r; is Update.State.Loading -> s.r; is Update.State.Failed -> s.r; else -> return }
    Column(Modifier.fillMaxWidth().padding(bottom = 24.dp).clip(RoundedCornerShape(12.dp)).background(pal.surface).padding(16.dp)) {
        Text(tx("Rustproof {0} hazır", r.version), style = Type.item)
        val news = Update.news(r.body.orEmpty()).joinToString("\n") { it.removePrefix("- ").replace("**", "").replace("`", "") }
        Text(if (s is Update.State.Failed) s.why else news.ifEmpty { tx("Kayıtların ve ayarların yerinde kalır.") }, Modifier.padding(top = 4.dp), style = Type.meta, color = if (s is Update.State.Failed) pal.rust else pal.muted)
        if (s is Update.State.Loading) {
            Box(Modifier.padding(top = 16.dp).fillMaxWidth().height(4.dp).clip(CircleShape).background(pal.raised)) { Box(Modifier.fillMaxWidth(s.done).fillMaxHeight().background(pal.ink)) }
            Text(tx("İndiriliyor, yüzde {0}", (s.done * 100).toInt()), Modifier.padding(top = 8.dp), style = Type.meta, color = pal.muted)
        } else Row(Modifier.padding(top = 16.dp), Arrangement.spacedBy(8.dp)) {
            Btn(if (s is Update.State.Failed) tx("Yeniden dene") else tx("İndir ve kur"), { Update.install(ctx, r) }, Modifier.weight(1f), height = 48.dp)
            TextBtn(tx("Sonra"), color = pal.muted) { Update.later() }
        }
    }
}
