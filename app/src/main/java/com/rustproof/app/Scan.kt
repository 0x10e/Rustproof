package com.rustproof.app

import android.content.Context
import android.graphics.Bitmap
import android.graphics.ImageDecoder
import android.net.Uri
import com.google.android.gms.tasks.Task
import com.google.mlkit.vision.common.InputImage
import com.google.mlkit.vision.pose.Pose
import com.google.mlkit.vision.pose.PoseDetection
import com.google.mlkit.vision.pose.PoseLandmark
import com.google.mlkit.vision.pose.defaults.PoseDetectorOptions
import com.google.mlkit.vision.text.TextRecognition
import com.google.mlkit.vision.text.latin.TextRecognizerOptions
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlinx.coroutines.withContext
import kotlin.coroutines.resume
import kotlin.coroutines.resumeWithException
import kotlin.math.hypot

/** Fotoğraftan yazı ve vücut oranı okur. İkisi de telefonun içinde çalışır, fotoğraf saklanmaz. */
object Scan {
    private suspend fun <T> Task<T>.wait(): T = suspendCancellableCoroutine { c -> addOnSuccessListener { c.resume(it) }; addOnFailureListener { c.resumeWithException(it) }; addOnCanceledListener { c.cancel() } }

    /** Yönü düzeltilmiş, en uzun kenarı en çok 2400 piksel. */
    suspend fun load(ctx: Context, uri: Uri): Bitmap = withContext(Dispatchers.IO) {
        ImageDecoder.decodeBitmap(ImageDecoder.createSource(ctx.contentResolver, uri)) { d, info, _ ->
            d.allocator = ImageDecoder.ALLOCATOR_SOFTWARE
            val k = 2400f / maxOf(info.size.width, info.size.height)
            if (k < 1) d.setTargetSize((info.size.width * k).toInt().coerceAtLeast(1), (info.size.height * k).toInt().coerceAtLeast(1))
        }
    }

    suspend fun text(b: Bitmap): String = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS).use { r ->
        Layout.text(r.process(InputImage.fromBitmap(b, 0)).wait().textBlocks.flatMap { it.lines }.mapNotNull { l -> l.boundingBox?.let { Piece(l.text, it.left, it.top, it.right, it.bottom) } })
    }

    /** Omuzdan ayak bileğine kadar görünmüyorsa null. */
    suspend fun body(b: Bitmap): Ratios? = PoseDetection.getClient(PoseDetectorOptions.Builder().setDetectorMode(PoseDetectorOptions.SINGLE_IMAGE_MODE).build()).use { d ->
        ratios(points(d.process(InputImage.fromBitmap(b, 0)).wait()))
    }

    private fun points(p: Pose): Map<Int, Pair<Float, Float>> = p.allPoseLandmarks.filter { it.inFrameLikelihood >= .6f }.associate { it.landmarkType to (it.position.x to it.position.y) }

    /** Uyluk ve kol uzunluğunun gövdeye oranı. İki yan da görünüyorsa ortalaması alınır. */
    fun ratios(p: Map<Int, Pair<Float, Float>>): Ratios? {
        fun len(vararg k: Int): Double? = k.toList().zipWithNext().map { (a, b) -> hypot((p[a] ?: return null).first - (p[b] ?: return null).first, p[a]!!.second - p[b]!!.second).toDouble() }.sum()
        /** Bükülü kol fotoğrafta kısa görünür; yalnızca düz duran ölçülür. */
        fun straight(a: Int, b: Int, c: Int): Double? { val whole = len(a, b, c) ?: return null; return whole.takeIf { len(a, c)!! >= .96 * whole } }
        fun mean(vararg x: Double?) = x.filterNotNull().takeIf { it.isNotEmpty() }?.average()
        val body = mean(len(PoseLandmark.LEFT_SHOULDER, PoseLandmark.LEFT_HIP), len(PoseLandmark.RIGHT_SHOULDER, PoseLandmark.RIGHT_HIP)) ?: return null
        val leg = mean(len(PoseLandmark.LEFT_HIP, PoseLandmark.LEFT_KNEE), len(PoseLandmark.RIGHT_HIP, PoseLandmark.RIGHT_KNEE)) ?: return null
        val arm = mean(straight(PoseLandmark.LEFT_SHOULDER, PoseLandmark.LEFT_ELBOW, PoseLandmark.LEFT_WRIST), straight(PoseLandmark.RIGHT_SHOULDER, PoseLandmark.RIGHT_ELBOW, PoseLandmark.RIGHT_WRIST)) ?: return null
        val shin = mean(len(PoseLandmark.LEFT_KNEE, PoseLandmark.LEFT_ANKLE), len(PoseLandmark.RIGHT_KNEE, PoseLandmark.RIGHT_ANKLE)) ?: return null
        // Eğilmiş, oturmuş ya da kameraya çok yakın birinden ölçü çıkmaz.
        if (body <= 0 || leg / body !in .5..1.5 || arm / body !in .9..1.7 || leg / shin !in .65..1.5) return null
        return Ratios(Math.round(leg / body * 100) / 100.0, Math.round(arm / body * 100) / 100.0)
    }
}
