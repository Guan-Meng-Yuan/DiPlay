package com.shilapi.xcertplay.media

import android.content.Context
import java.util.concurrent.CompletableFuture
import java.util.concurrent.atomic.AtomicLong

/** Starlight builds do not drive BYD ambient lamps; the API stays as no-ops for the media sink. */
object AmbientMusicController {
    private val sequence = AtomicLong()
    private val activeSink = AtomicLong()
    private val activeRenderer = AtomicLong()

    @Volatile internal var rebaseLamp: (String) -> Unit = {}

    @Synchronized fun openSink(context: Context?, diagnostic: (String) -> Unit = {}): Long {
        if (context == null) return 0L
        val token = sequence.incrementAndGet()
        activeSink.set(token)
        activeRenderer.set(0L)
        return token
    }

    @Synchronized internal fun openRenderer(
        sink: Long,
        envelope: AmbientMusicEnvelope,
        playback: () -> Pair<Int, Boolean>,
    ): Long {
        if (sink == 0L || sink != activeSink.get()) return 0L
        val token = sequence.incrementAndGet()
        activeRenderer.set(token)
        return token
    }

    @Synchronized internal fun reopenRenderer(
        sink: Long,
        token: Long,
        envelope: AmbientMusicEnvelope,
        playback: () -> Pair<Int, Boolean>,
    ): Long = if (token == 0L || token != activeRenderer.get()) 0L else openRenderer(sink, envelope, playback)

    internal fun wantsPcm(token: Long): Boolean = false

    internal fun wantsBands(token: Long): Boolean = false

    @Synchronized fun claimPlaybackOwner(owner: Any) = Unit

    fun albumColorChanged(owner: Any, color: Int?) = Unit

    fun phonePlaybackChanged(owner: Any, playing: Boolean): Boolean = false

    @Synchronized fun releasePlaybackOwner(owner: Any): Boolean = false

    fun checkSupport(context: Context): CompletableFuture<Boolean> =
        CompletableFuture.completedFuture(false)

    fun settingsChanged(context: Context) = Unit

    @Synchronized internal fun closeRenderer(token: Long) {
        if (token == 0L || !activeRenderer.compareAndSet(token, 0L)) return
    }

    @Synchronized fun closeSink(token: Long) {
        if (token == 0L || !activeSink.compareAndSet(token, 0L)) return
        activeRenderer.set(0L)
    }
}