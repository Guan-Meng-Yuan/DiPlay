package com.shilapi.xcertplay.hud

data class BydVehicleCapabilities(
    val batterySupported: Boolean = false,
    val motionSupported: Boolean = false,
    val gearSupported: Boolean = false,
) {
    companion object {
        fun empty() = BydVehicleCapabilities()
    }
}