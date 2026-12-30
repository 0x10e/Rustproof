package com.rustproof.app

import android.Manifest
import android.app.AlarmManager
import android.app.NotificationManager
import android.content.Intent
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.Shadows.shadowOf
import org.robolectric.annotation.Config

/** Alarm çalınca doğru bildirim gelir, düğmeleri veriyi değiştirir. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [36], qualifiers = "tr-rTR")
class ReminderTest {
    private val app = RuntimeEnvironment.getApplication()
    private val nm = app.getSystemService(NotificationManager::class.java)
    private fun send(a: String) = ReminderReceiver().onReceive(app, Intent(a))
    private fun title(k: Kind) = shadowOf(nm).getNotification(k.ordinal + 1)?.extras?.getString("android.title")

    @Before fun setup() { shadowOf(app).grantPermissions(Manifest.permission.POST_NOTIFICATIONS); Reminders.visible = false; Store.loadSample() }

    @Test fun `kreatin alinmissa susar, alinmamissa gelir, Aldim isaretler`() {
        send("fire.CREATINE"); assertNull(title(Kind.CREATINE))
        Store.update { it.take(Store.today, true, false) }
        send("fire.CREATINE"); assertEquals("Kreatin vakti", title(Kind.CREATINE))
        assertEquals(listOf("Aldım", "15 dk ertele"), shadowOf(nm).getNotification(Kind.CREATINE.ordinal + 1).actions.map { it.title.toString() })
        send("take.CREATINE"); assertTrue(Store.state.supplements[Store.today]!!.creatine); assertNull(title(Kind.CREATINE))
    }
    @Test fun `pas bildirimi ve pasli birakma`() {
        send("fire.RUST"); assertEquals("Dünkü plakan paslandı", title(Kind.RUST))
        send("close.RUST"); assertNull(Store.state.rusty(Store.today)); send("fire.RUST"); assertNull(title(Kind.RUST))
    }
    @Test fun `ertele yeni alarm kurar`() {
        send("snooze.PROTEIN"); val at = Store.state.snooze["PROTEIN"]!!
        assertTrue(shadowOf(app.getSystemService(AlarmManager::class.java)).scheduledAlarms.any { it.triggerAtMs == at })
    }
    @Test fun `dinlenme sayaci bildirimi cikar, bitince haber verir`() {
        Store.update { it.copy(rest = Rest(System.currentTimeMillis() + 60_000, 60_000)) }
        val n = shadowOf(nm).getNotification(100); assertNotNull(n); assertTrue(n.extras.getBoolean("android.chronometerCountDown"))
        send("add.REST"); assertEquals(75_000, Store.state.rest!!.length)
        Store.update { it.copy(rest = Rest(System.currentTimeMillis() - 1, 60_000)) }
        send("fire.REST"); assertNull(Store.state.rest); assertNull(shadowOf(nm).getNotification(100)); assertEquals("Dinlenme bitti", title(Kind.REST))
    }
    @Test fun `kendi hatirlatman gunde bir kez gelir`() {
        val r = Reminder("Su iç", "00:00", (1..7).toSet(), id = "su")
        Store.update { it.copy(custom = listOf(r)) }
        send("fire.CUSTOM"); assertEquals("Su iç", shadowOf(nm).getNotification("su".hashCode()).extras.getString("android.title"))
        assertEquals(Store.today, Store.state.custom.single().sent); nm.cancelAll()
        send("fire.CUSTOM"); assertNull(shadowOf(nm).getNotification("su".hashCode()))
        assertEquals(Store.today, Reminders.settle(r).sent)
    }
}
