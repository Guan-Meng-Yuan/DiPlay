package com.shilapi.xcertplay.orchestration

/** One summary line per CarPlay session: how much route guidance the iPhone sent. */
internal class RouteGuidanceTally {
    private val lock = Any()
    private var updates = 0
    private var maneuvers = 0

    fun accept(messageId: Int, @Suppress("UNUSED_PARAMETER") payload: ByteArray) = synchronized(lock) {
        when (messageId) {
            ROUTE_GUIDANCE_UPDATE -> updates++
            ROUTE_GUIDANCE_MANEUVER_UPDATE -> maneuvers++
        }
    }

    fun finish(): String = synchronized(lock) {
        val line = "route guidance updates=$updates maneuvers=$maneuvers"
        updates = 0
        maneuvers = 0
        line
    }

    companion object {
        private const val ROUTE_GUIDANCE_UPDATE = 0x5201
        private const val ROUTE_GUIDANCE_MANEUVER_UPDATE = 0x5202
    }
}