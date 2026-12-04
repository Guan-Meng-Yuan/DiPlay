package com.shilapi.xcertplay.hud

import android.content.Context

object BydAdbAccess {
    enum class State { UNAVAILABLE, CONNECTED, DENIED, READY, NOT_APPROVED, ADB_OFF, PAIRING_ONLY }
    data class Status(
        val state: State,
        val address: String? = null,
        val batteryPercent: Int? = null,
        val rangeKm: Int? = null,
        val speedKmh: Int? = null,
        val gear: Int? = null,
    )
    fun status(@Suppress("UNUSED_PARAMETER") context: Context) = Status(State.UNAVAILABLE)
}