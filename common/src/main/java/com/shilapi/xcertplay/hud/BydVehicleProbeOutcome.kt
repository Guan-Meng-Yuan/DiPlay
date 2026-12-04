package com.shilapi.xcertplay.hud

data class BydVehicleProbeOutcome(
    val access: BydAdbAccess.State,
    val capabilities: BydVehicleCapabilities? = null,
    val error: String? = null,
)