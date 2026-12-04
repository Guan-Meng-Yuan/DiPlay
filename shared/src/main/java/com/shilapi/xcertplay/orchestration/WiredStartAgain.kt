package com.shilapi.xcertplay.orchestration

import com.shilapi.xcertplay.transport.Iap2WiredControlClient.StartAgain

/**
 * Whether DiPlay sends `carplay-start-session` again on USB.
 *
 * The iPhone tries DiPlay's AirPlay listener right after the request, for about 7 s, and does not try again on its
 * own. While it still holds the CarPlay session of a DiPlay that ended without closing it (DiPlay stopped or
 * replaced while connected), it keeps the NCM link NAKed 15–26 s after the request: every SYN-ACK is dropped and
 * the attempt fails at [WiredStartWatchdog.TIMEOUT_MILLIS] (#889, #610). Once the link opens, a second request
 * makes it connect at once. A link that was open before the request let the iPhone's own attempt through, as on head
 * units where it opens first (#888, #890), so the request is not repeated there.
 */
internal object WiredStartAgain {
    /** How long the iPhone may stay silent on the opened link before the request is repeated. */
    const val QUIET_MILLIS = 1_000L

    /**
     * If NCM stayed NAKed this long after the first start-session, the iPhone's first AirPlay
     * attempt window is usually over; resend as soon as the pipe opens.
     */
    const val LATE_LINK_MILLIS = 3_000L

    fun decide(
        nowNanos: Long,
        startSentAtNanos: Long,
        linkOpenedAtNanos: Long?,
        sessionActive: Boolean,
        connectionAttemptSinceLinkOpened: Boolean,
    ): StartAgain {
        if (sessionActive || connectionAttemptSinceLinkOpened) return StartAgain.DONE
        if (linkOpenedAtNanos == null) return StartAgain.WAIT
        val linkLag = linkOpenedAtNanos - startSentAtNanos
        if (linkLag < 0) return StartAgain.DONE
        // Late NCM open: do not wait for quiet — the first try already timed out on the phone.
        if (linkLag >= LATE_LINK_MILLIS * NANOS_PER_MILLI) return StartAgain.SEND
        if (nowNanos - linkOpenedAtNanos < QUIET_MILLIS * NANOS_PER_MILLI) return StartAgain.WAIT
        return StartAgain.SEND
    }

    private const val NANOS_PER_MILLI = 1_000_000L
}
