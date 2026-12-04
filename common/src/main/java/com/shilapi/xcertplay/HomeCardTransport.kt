package com.shilapi.xcertplay

/** The home card's session is the one DiPlay opened; Starlight is USB wired only. */
internal object HomeCardTransport {
    fun wired(sessionRunning: Boolean, @Suppress("UNUSED_PARAMETER") wirelessSelected: Boolean): Boolean =
        sessionRunning
}