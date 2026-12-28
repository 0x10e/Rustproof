package com.rustproof.app

import org.junit.Assert.*
import org.junit.Test

class WorkoutUiTest : UiBase() {
    @Test fun antrenman() {
        sample(ThemeMode.LIGHT); shot("w1-bugun")
        tap("Devam et"); shot("w2-antrenman")
        desc("kg artır"); tap("Seti tamamla"); assertNotNull(Store.state.rest); shot("w3-rekor")
        desc("22,5 kg".let { _ -> Store.state.sets(Store.today).first { !it.done }.let { "${num(it.kg)} kg" } }); shot("w4-sayi"); tap("Tamam")
        rule.runOnUiThread { while (true) { val s = Store.state.sets(Store.today).firstOrNull { !it.done } ?: break; Store.update { it.tick(Store.today, s).copy(rest = null) } } }; settle()
        tap("Antrenmanı bitir"); settle(2500); shot("w5-bitti")
        assertEquals(Status.DONE, Store.state.history[Store.today]!!.status); assertTrue("PROTEIN" in Store.state.snooze)
        tap("Geri al"); assertNull(Store.state.history[Store.today]); see("Bütün setler tamam")
        tap("Antrenmanı bitir"); settle(2500); tap("Tamam"); see("Bugün tamam"); shot("w6-tamam")
    }
    @Test fun telafi() {
        sample(ThemeMode.DARK); tap("Dünkü plaka paslandı"); shot("w7-pas"); tap("Telafi et"); see("Telafi"); shot("w8-telafi")
        val y = Store.state.active!!; assertEquals(6, Store.state.sets(y).size)
        repeat(6) { tap("Seti tamamla") }
        tap("Antrenmanı bitir"); settle(2500); see("Pas temizlendi"); shot("w9-temiz"); assertEquals(Status.SHORT, Store.state.history[y]!!.status)
    }
}
