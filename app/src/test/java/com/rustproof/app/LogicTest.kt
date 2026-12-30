package com.rustproof.app

import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import java.time.LocalDateTime
import java.time.ZoneId

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [36], qualifiers = "tr-rTR")
class LogicTest {
    private val mon = "2026-12-21"
    private val w = Workout("A", PlateColor.RED, listOf(Exercise("Bench press", 3, 8, 60.0), Exercise("Dips", 2, 10, 0.0)))
    private val base = AppState(last = mon, program = mapOf(1 to w, 3 to w.copy(name = "B")))
    private fun AppState.all(d: String) = sets(d).filter { !it.done }.fold(this) { s, x -> s.tick(d, x) }
    private fun ms(s: String) = LocalDateTime.parse(s).atZone(ZoneId.systemDefault()).toInstant().toEpochMilli()

    @Test fun `yapilmayan gun paslanir, dinlenme gunu paslanmaz`() {
        val s = base.roll(plus(mon, 2))
        assertEquals(Status.MISSED, s.history[mon]!!.status); assertEquals(1, s.history.size)
    }
    @Test fun `ayni gun ikinci kez kapatmak bir sey degistirmez`() = assertSame(base, base.roll(mon))
    @Test fun `yarisi yapilan antrenman kisa sayilir, azi paslanir`() {
        fun n(k: Int) = base.sets(mon).take(k).fold(base) { s, x -> s.tick(mon, x) }.roll(plus(mon, 1)).history[mon]!!.status
        assertEquals(Status.MISSED, n(2)); assertEquals(Status.SHORT, n(3))
    }
    @Test fun `tam antrenman plaka, hacim ve rekor kaydeder`() {
        val s = base.all(mon).finish(mon)
        val r = s.history[mon]!!
        assertEquals(Status.DONE, r.status); assertEquals(5, r.sets); assertEquals(3 * 8 * 60.0, r.volume, 0.0)
        assertEquals(60.0, s.best["Bench press"]!!.kg, 0.0); assertEquals(0, r.prs)
    }
    @Test fun `rekor yalnizca onceki en iyiyi gecince`() {
        val s = base.all(mon).finish(mon); val d = plus(mon, 2)
        val x = s.sets(d).first(); assertFalse(s.isRecord(d, x))
        val h = s.adjust(d, x, kg = 62.5); assertTrue(h.isRecord(d, h.sets(d).first()))
        val t = h.tick(d, h.sets(d).first()); assertTrue(t.sets(d).first().pr)
        assertFalse("ayni agirlik ikinci sette rekor degil", t.isRecord(d, t.sets(d)[1]))
        assertEquals(1, t.all(d).let { it.finish(d) }.history[d]!!.prs.coerceAtMost(1))
    }
    @Test fun `kilo degisikligi kalan setlere tasinir, bitenlere degil`() {
        val a = base.tick(mon, base.sets(mon)[0]); val b = a.adjust(mon, a.sets(mon)[1], kg = 65.0)
        assertEquals(listOf(60.0, 65.0, 65.0, 0.0, 0.0), b.sets(mon).map { it.kg })
    }
    @Test fun `gecen seferki kilo sonraki antrenmana gelir`() {
        val a = base.adjust(mon, base.sets(mon)[0], kg = 70.0).all(mon).finish(mon)
        assertEquals(70.0, a.sets(plus(mon, 7)).first().kg, 0.0)
    }
    @Test fun `telafi pasi temizler ve yalnizca ertesi gun acik`() {
        val tue = plus(mon, 1); val s = base.roll(tue)
        assertEquals(mon, s.rusty(tue)); assertNull(base.roll(plus(mon, 2)).rusty(plus(mon, 2)))
        val r = s.recover(tue); assertEquals(5, r.sets(mon).size)
        assertEquals(Status.DONE, r.all(mon).finish(mon).history[mon]!!.status)
    }
    @Test fun `bugun de antrenman varsa telafi kisa`() {
        val tue = plus(mon, 1); val s = base.copy(program = base.program + (2 to w)).roll(tue).recover(tue)
        assertEquals(4, s.sets(mon).size); assertEquals(Status.SHORT, s.all(mon).finish(mon).history[mon]!!.status)
    }
    @Test fun `yarina tasima`() {
        val tue = plus(mon, 1); val s = base.move(mon, tue)
        assertNull(s.planOn(mon)); assertEquals("A", s.planOn(tue)!!.name); assertNull(s.roll(tue).history[mon])
        val back = s.move(tue, mon); assertEquals("A", back.planOn(mon)!!.name); assertNull(back.planOn(tue))
    }
    @Test fun `mola paslandirmaz ve orana girmez`() {
        val s = base.pauseFor(mon, 7).roll(plus(mon, 8))
        assertEquals(Status.PAUSED, s.history[mon]!!.status); assertNull(s.pause)
        assertEquals(1, s.stats(plus(mon, 8)).planned)
    }
    @Test fun `kusursuz hafta serisi kacirmada kesilir`() {
        fun rec(st: Status) = Record("A", PlateColor.RED, st, 5, 5, 0.0)
        val t = "2026-12-23"
        val h = mapOf(plus(mon, -7) to rec(Status.DONE), plus(mon, -14) to rec(Status.SHORT), plus(mon, -21) to rec(Status.MISSED), plus(mon, -28) to rec(Status.DONE))
        assertEquals(2, base.copy(history = h).stats(t).perfectWeeks)
    }
    @Test fun `hatirlatma zamanlari`() {
        val t = Reminders.nextTimes(base, mon, ms("2026-12-21T10:00:00"))
        assertEquals(ms("2026-12-21T18:30:00"), t[Kind.TRAIN]); assertEquals(ms("2026-12-21T20:30:00"), t[Kind.LATE])
        assertEquals(ms("2026-12-22T09:30:00"), t[Kind.RUST]); assertEquals(ms("2026-12-22T09:00:00"), t[Kind.CREATINE])
        assertEquals(ms("2026-12-28T08:00:00"), t[Kind.WEIGH]); assertNull(t[Kind.PROTEIN]); assertNull(t[Kind.REST])
    }
    @Test fun `antrenman basladiysa bugun icin durtme yok`() {
        val s = base.tick(mon, base.sets(mon)[0])
        assertEquals(ms("2026-12-23T18:30:00"), Reminders.nextTimes(s, mon, ms("2026-12-21T10:00:00"))[Kind.TRAIN])
    }
    @Test fun `kendi hatirlatman gun secer ve erteleme one gecer`() {
        val r = Reminder("Su", "14:00", setOf(2, 4), id = "x"); val s = base.copy(custom = listOf(r))
        assertEquals(ms("2026-12-22T14:00:00"), Reminders.nextTimes(s, mon, ms("2026-12-21T10:00:00"))[Kind.CUSTOM])
        val z = s.copy(snooze = mapOf("CUSTOM:x" to ms("2026-12-21T10:15:00")))
        assertEquals(ms("2026-12-21T10:15:00"), Reminders.nextTimes(z, mon, ms("2026-12-21T10:00:00"))[Kind.CUSTOM])
        assertNull(Reminders.nextTimes(s.copy(custom = listOf(r.copy(on = false))), mon, ms("2026-12-21T10:00:00"))[Kind.CUSTOM])
    }
    @Test fun `telafide yapilan setler durur ve yarisi yetince sayilir`() {
        val tue = plus(mon, 1); val a = base.tick(mon, base.sets(mon)[0]).tick(mon, base.sets(mon)[1]).roll(tue)
        assertEquals(Status.MISSED, a.history[mon]!!.status)
        val r = a.recover(tue); assertEquals(2, r.sets(mon).count { it.done }); assertSame(r, r.recover(tue))
        val t = r.tick(mon, r.sets(mon)[2]); assertEquals(t.startToday().sets(mon), t.sets(mon)); assertNull(t.startToday().active)
        assertEquals(Status.SHORT, t.roll(plus(mon, 2)).history[mon]!!.status)
        assertNull("programi silinen gun telafi edilmez", a.copy(program = emptyMap()).rusty(tue))
    }
    @Test fun `gece yarisini gecen antrenman kesilmez`() {
        val s = base.tick(mon, base.sets(mon)[0]); val t0 = s.sessions[mon]!!.startedAt; val h = 3_600_000L
        assertTrue(s.running(t0 + 2 * h)); assertFalse(s.running(t0 + 4 * h)); assertFalse(base.running(t0)); assertFalse(s.all(mon).finish(mon).running(t0 + h))
        val tue = plus(mon, 1); val r = base.roll(tue).recover(tue).let { it.tick(mon, it.sets(mon)[0]) }
        assertTrue(r.running(r.sessions[mon]!!.startedAt + h))
    }
    @Test fun `saat geri alininca ileri gunler acilir, ayni aralik iki kez paslanmaz`() {
        val far = plus(mon, 9); val s = base.all(mon).finish(mon).roll(far)
        assertEquals(2, s.history.values.count { it.status == Status.MISSED })
        val back = s.roll(plus(mon, 1)); assertEquals(setOf(mon), back.history.keys)
        assertEquals(s.history, back.roll(far).history); assertEquals("", back.roll(far).high)
        val gone = s.copy(history = s.history - plus(mon, 2)).roll(mon) // elle silinen gun geri gelmez
        assertNull(gone.roll(far).history[plus(mon, 2)])
    }
    @Test fun `mola haftasi seriyi kesmez, mola yapilan setleri silmez`() {
        fun rec(st: Status) = Record("A", PlateColor.RED, st, 5, 5, 0.0);
        val t = "2026-12-23"
        val h = mapOf(plus(mon, -7) to rec(Status.DONE), plus(mon, -14) to rec(Status.PAUSED), plus(mon, -21) to rec(Status.DONE), plus(mon, -28) to rec(Status.MISSED))
        assertEquals(2, base.copy(history = h).stats(t).perfectWeeks)
        val s = base.sets(mon).take(3).fold(base) { a, x -> a.tick(mon, x) }.pauseFor(mon, 7)
        assertEquals(Status.SHORT, s.history[mon]!!.status); assertEquals(0, s.history[mon]!!.minutes)
    }
    @Test fun `program degisince bugun yapilanlar kaybolmaz`() {
        val yeni = mapOf(1 to w.copy(name = "Yeni")); val s = base.all(mon).adopt(mon, yeni)
        assertEquals(Status.DONE, s.history[mon]!!.status); assertEquals("A", s.history[mon]!!.name); assertEquals(yeni, s.program)
    }
    @Test fun `eklenen set son kiloyla gelir, tekrar degisince kilo kalir`() {
        val a = base.adjust(mon, base.sets(mon)[0], kg = 70.0).all(mon).finish(mon); val e = w.exercises[0]; val d = plus(mon, 7)
        fun AppState.with(x: Exercise) = edited(e, x).copy(program = program + (1 to w.copy(exercises = listOf(x) + w.exercises.drop(1))))
        assertEquals(List(5) { 70.0 }, a.with(e.copy(sets = 5)).sets(d).filter { it.ex.id == e.id }.map { it.kg })
        assertEquals(List(3) { 70.0 to 5 }, a.with(e.copy(reps = 5)).sets(d).filter { it.ex.id == e.id }.map { it.kg to it.reps })
        assertEquals(List(3) { 80.0 }, a.with(e.copy(kg = 80.0)).sets(d).filter { it.ex.id == e.id }.map { it.kg })
    }
    @Test fun `destekli harekette az destek rekordur`() {
        assertTrue(better("Destekli barfiks", 30.0, 8, 40.0, 8)); assertFalse(better("Destekli barfiks", 50.0, 8, 40.0, 8)); assertTrue(better("Bench press", 50.0, 8, 40.0, 8)); assertTrue(better("Destekli barfiks", 40.0, 9, 40.0, 8))
    }
    @Test fun `gece icilen protein biten antrenmanindir`() {
        val tue = plus(mon, 1); val s = base.all(mon).finish(mon).roll(tue)
        assertEquals(mon, s.proteinDay(tue, 1)); assertEquals(tue, s.proteinDay(tue, 9)); assertEquals(tue, s.take(mon, false, true).proteinDay(tue, 1)); assertEquals(tue, base.roll(tue).proteinDay(tue, 1))
    }
    @Test fun `telefon kapaliyken gecen hatirlatma ayni gun calar`() {
        val now = ms("2026-12-21T21:00:00"); val six = ms("2026-12-21T18:30:00"); val eight = ms("2026-12-21T20:30:00")
        assertEquals(setOf(Kind.TRAIN), Reminders.late(base, mon, now, mapOf(Kind.TRAIN to six))); assertEquals(setOf(Kind.LATE), Reminders.late(base, mon, now, mapOf(Kind.TRAIN to six, Kind.LATE to eight)))
        assertEquals(emptySet<Kind>(), Reminders.late(base, mon, now, mapOf(Kind.TRAIN to six - 86_400_000L))); assertEquals(emptySet<Kind>(), Reminders.late(base.all(mon).finish(mon), mon, now, mapOf(Kind.TRAIN to six)))
        assertFalse(Reminders.due(base.copy(settings = Settings(trainOn = false)), mon, Kind.TRAIN)); assertTrue(Reminders.due(base, mon, Kind.TRAIN))
    }
    @Test fun `kisisel hatirlatma gece yarisindan sonra takvim gununu izler`() {
        val s = base.copy(custom = listOf(Reminder("Su", "00:30", setOf(2), id = "x")))
        assertEquals(ms("2026-12-22T00:30:00"), Reminders.nextTimes(s, mon, ms("2026-12-22T00:10:00"))[Kind.CUSTOM])
    }
    private fun lifts(vararg l: Pair<String, Map<Int, Lift>>) = base.copy(lifts = l.associate { (n, m) -> n to m.mapKeys { plus(mon, it.key) } })
    @Test fun `hafta ve ay farki onceki donemin en iyi setine gore`() {
        val s = lifts("Bench press" to mapOf(-40 to Lift(50.0, 8), -10 to Lift(57.5, 8), -8 to Lift(60.0, 8), -3 to Lift(62.5, 8), 0 to Lift(65.0, 6)))
        val h = s.gains(mon, 7).moves.single(); assertEquals(60.0, h.from.kg, 0.0); assertEquals(5.0, h.kg, 0.0); assertTrue(h.up)
        assertEquals((65 * 1.2 / (60 * (1 + 8 / 30.0)) - 1) * 100, h.percent!!, 1e-6)
        assertEquals(15.0, s.gains(mon, 30).kg, 0.0)
    }
    @Test fun `onceki donemde yapilmayan hareket son gununle, yenisi ilk gunuyle karsilasir`() {
        val s = lifts("Squat" to mapOf(-50 to Lift(90.0, 5), -20 to Lift(80.0, 5), 0 to Lift(85.0, 5)), "Bench press" to mapOf(-2 to Lift(40.0, 8), 0 to Lift(42.5, 8)), "Leg press" to mapOf(0 to Lift(100.0, 8)), "Deadlift" to mapOf(-9 to Lift(100.0, 5)))
        val g = s.gains(mon, 7); assertEquals(mapOf("Squat" to 5.0, "Bench press" to 2.5), g.moves.associate { it.name to it.kg })
        assertTrue(lifts("Squat" to mapOf(0 to Lift(85.0, 5), 2 to Lift(95.0, 5))).gains(mon, 7).moves.isEmpty())
        assertTrue(AppState().gains(mon, 7).moves.isEmpty())
    }
    @Test fun `destekli, agirliksiz ve sureli hareketin farki`() {
        val g = lifts("Destekli barfiks" to mapOf(-7 to Lift(30.0, 8), 0 to Lift(25.0, 8)), "Dips" to mapOf(-7 to Lift(0.0, 10), 0 to Lift(0.0, 8)), "Plank" to mapOf(-7 to Lift(0.0, 40), 0 to Lift(0.0, 60))).gains(mon, 7).moves.associateBy { it.name }
        assertEquals(5.0, g.getValue("Destekli barfiks").kg, 0.0); assertTrue(g.getValue("Destekli barfiks").up); assertEquals((45.0 / 40 - 1) * 100, g.getValue("Destekli barfiks").percent!!, 1e-6)
        assertEquals(-2, g.getValue("Dips").reps); assertTrue(g.getValue("Dips").down); assertTrue(g.getValue("Dips").percent!! < 0)
        assertEquals(20, g.getValue("Plank").reps); assertNull(g.getValue("Plank").percent)
    }
    @Test fun `kasin setleri sayilir, eski kayitta gunluklerden bulunur`() {
        val s = base.all(mon).finish(mon); assertEquals(3, s.lifts["Bench press"]!![mon]!!.sets)
        assertEquals(5, s.gains(mon, 7).muscles.first { it.muscle == "gogus" }.sets)
        val old = s.copy(lifts = s.lifts.mapValues { (_, d) -> d.mapValues { it.value.copy(sets = 0) } })
        assertEquals(5, old.gains(mon, 7).muscles.first { it.muscle == "gogus" }.sets)
        val lost = old.copy(sessions = emptyMap()); assertTrue(lost.gains(mon, 7).muscles.isEmpty())
        val next = lost.copy(lifts = lost.lifts.mapValues { (_, d) -> d + (plus(mon, 7) to Lift(62.5, 8, 4)) }).gains(plus(mon, 7), 7).muscles.single()
        assertEquals(8, next.sets); assertNull(next.before); assertTrue(next.percent!! > 0)
    }
    @Test fun `vucut kilosunun farki`() {
        val s = base.copy(weights = mapOf(plus(mon, -20) to 78.0, plus(mon, -8) to 79.0, mon to 80.5))
        assertEquals(1.5, s.gains(mon, 7).body!!, 1e-9); assertEquals(2.5, s.gains(mon, 30).body!!, 1e-9); assertNull(s.gains(plus(mon, 20), 7).body)
    }
    @Test fun `plaka hesabi`() {
        assertEquals(listOf(20.0), platesPerSide(60.0)); assertEquals(listOf(25.0, 5.0, 2.5), platesPerSide(85.0))
        assertEquals(emptyList<Double>(), platesPerSide(20.0)); assertNull(platesPerSide(61.0)); assertNull(platesPerSide(10.0))
    }
}
