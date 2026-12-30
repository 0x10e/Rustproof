package com.rustproof.app

import android.Manifest
import android.app.AlarmManager
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.media.AudioAttributes
import android.net.Uri
import android.os.Build
import android.os.Handler
import android.os.Looper
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import java.time.Instant
import java.time.LocalDate
import java.time.LocalDateTime
import java.time.LocalTime
import java.time.ZoneId

enum class Kind(val channel: String) { TRAIN("train2"), LATE("train2"), RUST("rust2"), CREATINE("supplement2"), PROTEIN("supplement2"), WEIGH("weigh2"), REST("rest_done2"), CUSTOM("custom2") }

object Reminders {
    private const val REST_RUNNING = 100
    var visible = false

    fun createChannels(ctx: Context) {
        val nm = ctx.getSystemService(NotificationManager::class.java)
        // Kanalın sesi sonradan değişmez; ses değişince kimlik de değişir, eskisi silinir.
        for (old in listOf("train", "rust", "supplement", "weigh", "rest_done", "custom")) nm.deleteNotificationChannel(old)
        fun ch(id: String, name: String, importance: Int, sound: String?) = nm.createNotificationChannel(NotificationChannel(id, name, importance).apply {
            if (sound == null) setSound(null, null)
            else setSound(Uri.parse("android.resource://${ctx.packageName}/raw/$sound"), AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_NOTIFICATION).build())
        })
        ch("train2", tx("Antrenman"), NotificationManager.IMPORTANCE_HIGH, "gym_rest_done")
        ch("rust2", tx("Paslanan plaka"), NotificationManager.IMPORTANCE_HIGH, "gym_missed")
        ch("supplement2", tx("Kreatin ve protein"), NotificationManager.IMPORTANCE_HIGH, "soft_supplement")
        ch("custom2", tx("Kendi hatırlatmaların"), NotificationManager.IMPORTANCE_HIGH, "soft_supplement")
        ch("weigh2", tx("Tartı"), NotificationManager.IMPORTANCE_DEFAULT, "soft_weight")
        ch("rest_done2", tx("Dinlenme bitti"), NotificationManager.IMPORTANCE_HIGH, "gym_rest_done")
        ch("rest", tx("Dinlenme sayacı"), NotificationManager.IMPORTANCE_LOW, null)
    }

    private fun millis(day: String, time: String, plusHours: Long = 0) =
        LocalDateTime.of(date(day), LocalTime.parse(time)).plusHours(plusHours).atZone(ZoneId.systemDefault()).toInstant().toEpochMilli()

    /** Her hatırlatmanın bir sonraki zamanı. Yan etkisi yok, bu yüzden test edilebilir. */
    fun nextTimes(st: AppState, today: String, now: Long): Map<Kind, Long> {
        val s = st.settings
        val out = HashMap<Kind, Long>()
        fun first(kind: Kind, days: IntRange, ok: (String) -> Boolean, at: (String) -> Long) {
            days.map { plus(today, it) }.firstOrNull { ok(it) && at(it) > now }?.let { out[kind] = at(it) }
        }
        val waiting = { d: String -> st.openOn(d) && st.sets(d).let { l -> l.isNotEmpty() && l.none { it.done } } }
        if (s.trainOn) {
            first(Kind.TRAIN, 0..14, waiting) { millis(it, s.trainAt) }
            if (LocalTime.parse(s.trainAt).hour < 22) first(Kind.LATE, 0..14, waiting) { millis(it, s.trainAt, 2) }
            first(Kind.RUST, 0..14, { d -> val y = plus(d, -1); if (d == today) st.rusty(d) != null && st.active == null else st.openOn(y) }) { millis(it, "09:30") }
        }
        if (s.creatineOn) first(Kind.CREATINE, 0..1, { st.supplements[it]?.creatine != true }) { millis(it, s.creatineAt) }
        if (s.weighOn) first(Kind.WEIGH, 0..7, { weekday(it) == s.weighDay && st.weights[it] == null }) { millis(it, s.weighAt) }
        for ((k, t) in st.snooze) {
            val kind = Kind.entries.firstOrNull { it.name == k && on(s, it) } ?: continue
            val at = maxOf(t, now + 1000)
            out[kind] = minOf(out[kind] ?: Long.MAX_VALUE, at)
        }
        // Gece yarısını geçen antrenmanda uygulamanın günü dünde kalır, kişisel hatırlatmalar takvime uyar.
        val real = Instant.ofEpochMilli(now).atZone(ZoneId.systemDefault()).toLocalDate().toString()
        val own = st.custom.filter { it.on }.mapNotNull { r ->
            val regular = (0..7).map { plus(real, it) }.firstOrNull { weekday(it) in r.days && r.sent != it }?.let { maxOf(millis(it, r.time), now + 1000) }
            listOfNotNull(regular, st.snooze["CUSTOM:${r.id}"]?.let { maxOf(it, now + 1000) }).minOrNull()
        }
        own.minOrNull()?.let { out[Kind.CUSTOM] = it }
        st.rest?.let { out[Kind.REST] = maxOf(it.end, now) }
        return out
    }

    private fun on(s: Settings, k: Kind) = when (k) { Kind.TRAIN, Kind.LATE, Kind.RUST -> s.trainOn; Kind.CREATINE -> s.creatineOn; Kind.PROTEIN -> s.proteinOn; Kind.WEIGH -> s.weighOn; Kind.REST, Kind.CUSTOM -> true }

    /** Bu hatırlatma şu an gösterilmeli mi? Kurulduktan sonra durum değişmiş ya da ayarı kapatılmış olabilir. */
    fun due(st: AppState, today: String, kind: Kind, hour: Int = LocalTime.now().hour) = on(st.settings, kind) && when (kind) {
        Kind.TRAIN, Kind.LATE -> st.openOn(today) && st.sets(today).let { l -> l.isNotEmpty() && l.none { it.done } }
        Kind.RUST -> st.rusty(today) != null && st.active == null
        Kind.CREATINE -> st.supplements[today]?.creatine != true
        Kind.PROTEIN -> st.supplements[st.proteinDay(today, hour)]?.protein != true
        Kind.WEIGH -> st.weights[today] == null
        Kind.REST, Kind.CUSTOM -> false
    }

    /** Kurulmuş ama telefon kapalı olduğu için çalamamış alarmlar aynı gün içinde hemen çalar. set: en son ne zamana kurulduğu. */
    fun late(st: AppState, today: String, now: Long, set: Map<Kind, Long>): Set<Kind> {
        val out = set.filter { (k, at) -> at <= now && at >= millis(today, "00:00") && due(st, today, k) }.keys
        return if (Kind.LATE in out) out - Kind.TRAIN else out
    }
    private fun book(ctx: Context) = ctx.getSharedPreferences("alarms", Context.MODE_PRIVATE)
    fun fired(ctx: Context, kind: Kind) = book(ctx).edit().remove(kind.name).apply()

    private fun alarm(ctx: Context, kind: Kind) = PendingIntent.getBroadcast(
        ctx, kind.ordinal, Intent(ctx, ReminderReceiver::class.java).setAction("fire.${kind.name}"), PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
    )

    private var restListener: AlarmManager.OnAlarmListener? = null
    private var shownRest: Rest? = null

    fun schedule(ctx: Context) {
        val am = ctx.getSystemService(AlarmManager::class.java)
        val now = System.currentTimeMillis(); val book = book(ctx)
        val set = Kind.entries.filter { it != Kind.REST && it != Kind.CUSTOM }.mapNotNull { k -> book.getLong(k.name, 0).takeIf { it > 0 }?.let { k to it } }.toMap()
        val times = nextTimes(Store.state, Store.today, now) + late(Store.state, Store.today, now, set).associateWith { now + 1000 }
        book.edit().apply { for (k in Kind.entries) times[k]?.let { putLong(k.name, it) } ?: remove(k.name) }.apply()
        for (k in Kind.entries) {
            val pi = alarm(ctx, k)
            val at = times[k]
            when {
                at == null -> am.cancel(pi)
                am.canScheduleExactAlarms() -> am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, at, pi)
                else -> am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, at, pi)
            }
        }
        val rest = Store.state.rest
        if (rest != shownRest) {
            shownRest = rest
            restListener?.let { am.cancel(it) }
            restListener = null
            if (rest == null) NotificationManagerCompat.from(ctx).cancel(REST_RUNNING)
            else {
                // Tam zamanlı alarm izni yoksa bile süreç ayaktayken dinleyicili alarm dakik çalışır.
                if (!am.canScheduleExactAlarms()) restListener = AlarmManager.OnAlarmListener { restFinished(ctx) }.also {
                    am.setExact(AlarmManager.RTC_WAKEUP, rest.end, "rest", it, Handler(Looper.getMainLooper()))
                }
                NotificationManagerCompat.from(ctx).cancel(Kind.REST.ordinal + 1)
                showRest(ctx, rest)
            }
        }
    }

    fun restFinished(ctx: Context) {
        val r = Store.state.rest ?: return
        if (r.end > System.currentTimeMillis() + 400) return
        Store.update { it.copy(rest = null) }
        if (visible) Fx.rest() else {
            val st = Store.state; val day = st.active ?: Store.today
            val n = st.sets(day).firstOrNull { !it.done }
            post(ctx, Kind.REST.ordinal + 1, base(ctx, "rest_done2", tx("Dinlenme bitti"), n?.let { tx("{0}, {1}. set. {2}", it.ex.title, it.index + 1, load(it.kg, it.reps, it.ex.name)) } ?: tx("Sıradaki sete geç."), "workout").setTimeoutAfter(120_000))
        }
    }

    private fun open(ctx: Context, go: String) = PendingIntent.getActivity(
        ctx, go.hashCode(), Intent(ctx, MainActivity::class.java).setAction("go.$go").putExtra("go", go).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP),
        PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
    )

    private fun act(ctx: Context, action: String, kind: Kind) = PendingIntent.getBroadcast(
        ctx, 1000 + (action + kind.name).hashCode() % 100000, Intent(ctx, ReminderReceiver::class.java).setAction("$action.${kind.name}"),
        PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
    )

    private fun base(ctx: Context, channel: String, title: String, text: String, go: String) = NotificationCompat.Builder(ctx, channel)
        .setSmallIcon(R.drawable.ic_notif).setContentTitle(title).setContentText(text)
        .setStyle(NotificationCompat.BigTextStyle().bigText(text)).setContentIntent(open(ctx, go)).setAutoCancel(true)
        .setPriority(NotificationCompat.PRIORITY_HIGH)

    private fun showRest(ctx: Context, r: Rest) {
        val st = Store.state
        val n = st.sets(st.active ?: Store.today).firstOrNull { !it.done } ?: return
        val b = base(ctx, "rest", tx("Dinlenme"), tx("Sıradaki: {0}, {1}", n.ex.title, load(n.kg, n.reps, n.ex.name)), "workout")
            .setPriority(NotificationCompat.PRIORITY_LOW).setAutoCancel(false).setOngoing(true).setOnlyAlertOnce(true).setSilent(true)
            .setCategory(NotificationCompat.CATEGORY_STOPWATCH)
            .setWhen(r.end).setShowWhen(true).setUsesChronometer(true).setChronometerCountDown(true)
            .setTimeoutAfter((r.end - System.currentTimeMillis()).coerceAtLeast(1000) + 3000)
            .addAction(0, tx("+15 sn"), act(ctx, "add", Kind.REST)).addAction(0, tx("Geç"), act(ctx, "skip", Kind.REST))
            .setRequestPromotedOngoing(true)
        post(ctx, REST_RUNNING, b)
    }

    fun show(ctx: Context, kind: Kind) {
        val st = Store.state; val today = Store.today; val s = st.settings
        val day = if (st.planOn(today) != null) today else st.nextPlanned(today)
        val name = day?.let { st.planOn(it)?.title } ?: tx("Antrenman")
        val free = st.planOn(plus(today, 1)) == null // yarın doluysa taşınacak yer yok
        val b = when (kind) {
            Kind.TRAIN -> base(ctx, kind.channel, tx("Antrenman vakti"), tx("Bugün {0}. Plakan seni bekliyor.", name), "start")
                .addAction(0, tx("Başla"), open(ctx, "start")).apply { if (free) addAction(0, tx("Yarına taşı"), act(ctx, "move", kind)) }
            Kind.LATE -> base(ctx, kind.channel, tx("Bugünün plakası hâlâ boş"), tx("Tamamına vaktin yoksa 6 setlik kısa antrenman da sayılır."), "today")
                .addAction(0, tx("Kısa başla"), open(ctx, "short")).apply { if (free) addAction(0, tx("Yarına taşı"), act(ctx, "move", kind)) }
            Kind.RUST -> base(ctx, kind.channel, tx("Dünkü plakan paslandı"), if (st.openOn(today)) tx("Temizlemek için bugün son gün. 6 set yeter.") else tx("Temizlemek için bugün son gün."), "today")
                .addAction(0, tx("Telafi et"), open(ctx, "recover")).addAction(0, tx("Paslı kalsın"), act(ctx, "close", kind))
            Kind.CREATINE -> base(ctx, kind.channel, tx("Kreatin vakti"), tx("{0} kreatinini iç. Dinlenme günleri de dahil.", tx(s.creatineDose)), "today")
                .addAction(0, tx("Aldım"), act(ctx, "take", kind)).addAction(0, tx("15 dk ertele"), act(ctx, "snooze", kind))
            Kind.PROTEIN -> base(ctx, kind.channel, tx("Protein vakti"), tx("Antrenman bitti, {0} protein tozunu hazırla.", tx(s.proteinDose)), "today")
                .addAction(0, tx("Aldım"), act(ctx, "take", kind)).addAction(0, tx("15 dk ertele"), act(ctx, "snooze", kind))
            Kind.WEIGH -> base(ctx, kind.channel, tx("Tartılma günü"), tx("Kahvaltıdan önce tartıl, grafiğin güncel kalsın."), "weight")
                .addAction(0, tx("Kilomu gir"), open(ctx, "weight")).addAction(0, tx("15 dk ertele"), act(ctx, "snooze", kind))
            Kind.REST, Kind.CUSTOM -> return
        }
        post(ctx, kind.ordinal + 1, b)
    }

    /** Vakti gelen kişisel hatırlatmaları gösterir ve bugün için gösterildi diye işaretler. */
    fun fireCustom(ctx: Context) {
        val now = System.currentTimeMillis(); val today = LocalDate.now().toString(); val st = Store.state
        for (r in st.custom.filter { it.on }) {
            val key = "CUSTOM:${r.id}"
            val regular = weekday(today) in r.days && r.sent != today && millis(today, r.time) <= now + 1000
            if (!regular && (st.snooze[key] ?: Long.MAX_VALUE) > now + 1000) continue
            val snooze = PendingIntent.getBroadcast(ctx, r.id.hashCode(), Intent(ctx, ReminderReceiver::class.java).setAction("csnooze.${r.id}"), PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
            post(ctx, r.id.hashCode(), base(ctx, "custom2", r.title, tx("Saat {0}", r.time), "today").addAction(0, tx("15 dk ertele"), snooze))
            Store.update { s -> s.copy(snooze = s.snooze - key, custom = s.custom.map { if (it.id == r.id && regular) it.copy(sent = today) else it }) }
        }
    }

    /** Saati bugün için geçmiş bir hatırlatma kaydedilir kaydedilmez çalmasın. */
    fun settle(r: Reminder, today: String = LocalDate.now().toString()) = r.copy(sent = if (millis(today, r.time) <= System.currentTimeMillis()) today else "")

    private fun post(ctx: Context, id: Int, b: NotificationCompat.Builder) {
        if (Build.VERSION.SDK_INT >= 33 && ContextCompat.checkSelfPermission(ctx, Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) return
        NotificationManagerCompat.from(ctx).notify(id, b.build())
    }

    /** Bugünün antrenmanına başlandı: "vakti geldi" ve "hâlâ boş" bildirimleri kalkar. */
    fun started(ctx: Context) { cancel(ctx, Kind.TRAIN); cancel(ctx, Kind.LATE) }
    fun cancel(ctx: Context, kind: Kind) = NotificationManagerCompat.from(ctx).cancel(kind.ordinal + 1)
}

class ReminderReceiver : BroadcastReceiver() {
    override fun onReceive(ctx: Context, intent: Intent) {
        val (action, name) = (intent.action ?: return).split(".").takeIf { it.size == 2 } ?: return
        if (action == "csnooze") {
            Store.update { it.copy(snooze = it.snooze + ("CUSTOM:$name" to System.currentTimeMillis() + 15 * 60_000)) }
            NotificationManagerCompat.from(ctx).cancel(name.hashCode())
            return
        }
        val kind = Kind.entries.firstOrNull { it.name == name } ?: return
        Store.refreshDay()
        val today = Store.today
        when (action) {
            "fire" -> if (kind == Kind.REST) Reminders.restFinished(ctx) else if (kind == Kind.CUSTOM) Reminders.fireCustom(ctx) else {
                Reminders.fired(ctx, kind)
                if (Reminders.due(Store.state, today, kind)) Reminders.show(ctx, kind)
                Store.update { it.copy(snooze = it.snooze - kind.name) }
            }
            "take" -> { Store.update { it.take(if (kind == Kind.PROTEIN) it.proteinDay(today, LocalTime.now().hour) else today, kind == Kind.CREATINE, true) }; Fx.supplement() }
            "snooze" -> Store.update { it.copy(snooze = it.snooze + (kind.name to System.currentTimeMillis() + 15 * 60_000)) }
            "move" -> if (Store.state.openOn(today) && Store.state.planOn(plus(today, 1)) == null) Store.update { it.move(today, plus(today, 1)) }
            "close" -> Store.state.rusty(today)?.let { y -> Store.update { it.copy(closed = it.closed + y) } }
            "add" -> Store.update { s -> s.copy(rest = s.rest?.let { Rest(it.end + 15_000, it.length + 15_000) }) }
            "skip" -> Store.update { it.copy(rest = null) }
        }
        if (action != "fire") Reminders.cancel(ctx, kind)
        Reminders.schedule(ctx)
    }
}

/** Telefon yeniden açılınca, saat değişince ya da uygulama güncellenince alarmlar silinir; yeniden kur. */
class BootReceiver : BroadcastReceiver() {
    override fun onReceive(ctx: Context, intent: Intent) {
        Store.refreshDay()
        Reminders.schedule(ctx)
    }
}
