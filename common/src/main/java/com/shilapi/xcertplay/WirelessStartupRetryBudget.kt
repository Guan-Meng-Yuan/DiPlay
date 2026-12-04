package com.shilapi.xcertplay

import com.shilapi.xcertplay.airplay.AirPlaySession

class WirelessStartupRetryBudget {
    var retries: Int = 0
    fun manualRetry() = Unit
    fun disconnected() = Unit
    fun nextDelayMillis(): Long? = null
    fun firstFrame(@Suppress("UNUSED_PARAMETER") session: AirPlaySession, @Suppress("UNUSED_PARAMETER") elapsed: Long) = false
    fun resetIfStable(@Suppress("UNUSED_PARAMETER") session: AirPlaySession, @Suppress("UNUSED_PARAMETER") elapsed: Long) = false
}