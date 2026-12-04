package com.shilapi.xcertplay.hud

enum class BydVehicleField { BATTERY, WHEEL_SPEED, GEAR }
object BydVehicleFieldStore {
    fun load(@Suppress("UNUSED_PARAMETER") context: android.content.Context): Set<BydVehicleField> = emptySet()
    fun firmwareKey() = ""
    fun replaceAnyway(
        @Suppress("UNUSED_PARAMETER") context: android.content.Context,
        @Suppress("UNUSED_PARAMETER") expected: BydVehicleCapabilities?,
        @Suppress("UNUSED_PARAMETER") candidate: BydVehicleCapabilities?,
    ): Boolean = false
}

object BydFieldSource