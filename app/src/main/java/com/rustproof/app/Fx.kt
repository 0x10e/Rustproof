package com.rustproof.app

import android.content.Context
import android.media.AudioAttributes
import android.media.SoundPool
import android.os.VibrationAttributes
import android.os.VibrationEffect
import android.os.VibrationEffect.Composition.*
import android.os.Build
import android.os.Vibrator
import android.os.VibratorManager

/** Ses ve titreşim. Her olay ikisini birden taşır; ayarlardan ayrı ayrı kapanır. */
object Fx {
    private class P(val id: Int, val scale: Float, val delay: Int = 0)
    private class Cue(val sound: String, val prims: List<P>, val timings: LongArray, val amps: IntArray)

    private fun tick(name: String, i: Int) = Cue(name, listOf(P(PRIMITIVE_CLICK, .65f + .08f * i), P(PRIMITIVE_LOW_TICK, .35f, 14)), longArrayOf(14), intArrayOf(150 + 20 * i))
    private val ticks = listOf(tick("tick1", 1), tick("tick2", 2), tick("tick3", 3), tick("tick4", 4))
    private val undo = Cue("undo", listOf(P(PRIMITIVE_QUICK_FALL, .5f)), longArrayOf(18), intArrayOf(95))
    private val step = Cue("step", listOf(P(PRIMITIVE_TICK, .4f)), longArrayOf(6), intArrayOf(70))
    private val record = Cue("record", listOf(P(PRIMITIVE_THUD, .9f), P(PRIMITIVE_CLICK, 1f, 40), P(PRIMITIVE_QUICK_RISE, .65f, 30)), longArrayOf(0, 24, 44, 32), intArrayOf(0, 210, 0, 255))
    private val finish = Cue("finish", listOf(P(PRIMITIVE_THUD, 1f), P(PRIMITIVE_SPIN, .45f), P(PRIMITIVE_CLICK, .9f)), longArrayOf(0, 45, 70, 22), intArrayOf(0, 255, 0, 220))
    private val rest = Cue("rest_done", listOf(P(PRIMITIVE_CLICK, .8f), P(PRIMITIVE_CLICK, .85f, 120)), longArrayOf(0, 18, 117, 22), intArrayOf(0, 200, 0, 230))
    private val supplement = Cue("supplement", listOf(P(PRIMITIVE_LOW_TICK, .5f), P(PRIMITIVE_TICK, .7f, 14)), longArrayOf(0, 10, 14, 12), intArrayOf(0, 110, 0, 165))
    private val weight = Cue("weight", listOf(P(PRIMITIVE_TICK, .55f), P(PRIMITIVE_CLICK, .65f, 32)), longArrayOf(0, 10, 32, 14), intArrayOf(0, 120, 0, 170))
    private val missed = Cue("missed", listOf(P(PRIMITIVE_THUD, .55f), P(PRIMITIVE_LOW_TICK, .3f, 20)), longArrayOf(32), intArrayOf(130))
    private val cleaned = Cue("cleaned", listOf(P(PRIMITIVE_SLOW_RISE, .65f), P(PRIMITIVE_CLICK, .9f)), longArrayOf(0, 75, 20, 24), intArrayOf(0, 115, 0, 225))

    private lateinit var pool: SoundPool
    private lateinit var vibrator: Vibrator
    private val loaded = HashMap<String, Int>()

    private val files = mapOf(
        "gym_tick1" to R.raw.gym_tick1,
        "gym_tick2" to R.raw.gym_tick2,
        "gym_tick3" to R.raw.gym_tick3,
        "gym_tick4" to R.raw.gym_tick4,
        "gym_undo" to R.raw.gym_undo,
        "gym_step" to R.raw.gym_step,
        "gym_record" to R.raw.gym_record,
        "gym_finish" to R.raw.gym_finish,
        "gym_rest_done" to R.raw.gym_rest_done,
        "gym_supplement" to R.raw.gym_supplement,
        "gym_weight" to R.raw.gym_weight,
        "gym_missed" to R.raw.gym_missed,
        "gym_cleaned" to R.raw.gym_cleaned,
        "soft_tick1" to R.raw.soft_tick1,
        "soft_tick2" to R.raw.soft_tick2,
        "soft_tick3" to R.raw.soft_tick3,
        "soft_tick4" to R.raw.soft_tick4,
        "soft_undo" to R.raw.soft_undo,
        "soft_step" to R.raw.soft_step,
        "soft_record" to R.raw.soft_record,
        "soft_finish" to R.raw.soft_finish,
        "soft_rest_done" to R.raw.soft_rest_done,
        "soft_supplement" to R.raw.soft_supplement,
        "soft_weight" to R.raw.soft_weight,
        "soft_missed" to R.raw.soft_missed,
        "soft_cleaned" to R.raw.soft_cleaned,
        "click_tick1" to R.raw.click_tick1,
        "click_tick2" to R.raw.click_tick2,
        "click_tick3" to R.raw.click_tick3,
        "click_tick4" to R.raw.click_tick4,
        "click_undo" to R.raw.click_undo,
        "click_step" to R.raw.click_step,
        "click_record" to R.raw.click_record,
        "click_finish" to R.raw.click_finish,
        "click_rest_done" to R.raw.click_rest_done,
        "click_supplement" to R.raw.click_supplement,
        "click_weight" to R.raw.click_weight,
        "click_missed" to R.raw.click_missed,
        "click_cleaned" to R.raw.click_cleaned,
    )

    fun init(ctx: Context) {
        // Medya sesi: kulaklıkta duyulur ve çalan müziği kesmez.
        pool = SoundPool.Builder().setMaxStreams(4).setAudioAttributes(
            AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build()
        ).build()
        for ((name, id) in files) loaded[name] = pool.load(ctx, id, 1)
        vibrator = ctx.getSystemService(VibratorManager::class.java).defaultVibrator
    }

    fun tick(index: Int) = play(ticks[index.coerceIn(0, 3)])
    fun undo() = play(undo)
    fun step() = play(step)
    fun record() = play(record)
    fun finish() = play(finish)
    fun rest() = play(rest)
    fun supplement() = play(supplement)
    fun weight() = play(weight)
    fun missed() = play(missed)
    fun cleaned() = play(cleaned)

    private fun play(c: Cue) {
        val s = Store.state.settings
        if (s.sound) loaded[s.soundPack.name.lowercase(java.util.Locale.ROOT) + "_" + c.sound]?.let { pool.play(it, 1f, 1f, 1, 0, 1f) }
        if (!s.haptics || !vibrator.hasVibrator()) return
        val effect = if (vibrator.areAllPrimitivesSupported(*c.prims.map { it.id }.toIntArray()))
            VibrationEffect.startComposition().apply { c.prims.forEach { addPrimitive(it.id, it.scale, it.delay) } }.compose()
        else if (vibrator.hasAmplitudeControl()) VibrationEffect.createWaveform(c.timings, c.amps, -1)
        else VibrationEffect.createPredefined(if (c === step) VibrationEffect.EFFECT_TICK else VibrationEffect.EFFECT_CLICK)
        if (Build.VERSION.SDK_INT >= 33) vibrator.vibrate(effect, VibrationAttributes.createForUsage(VibrationAttributes.USAGE_TOUCH))
        else vibrator.vibrate(effect)
    }
}
