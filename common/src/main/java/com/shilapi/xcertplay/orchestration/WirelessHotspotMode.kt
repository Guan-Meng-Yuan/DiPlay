package com.shilapi.xcertplay.orchestration

/** Legacy wireless settings; Starlight builds are USB wired only. */
enum class WirelessHotspotMode {
    MANUAL, WIFI_P2P, EXISTING_WIFI, LOCAL_ONLY_HOTSPOT,
}

enum class ManualHotspotBand { AUTO, GHZ_2_4, GHZ_5 }

enum class ManualHotspotSecurity { OPEN, WPA2, WPA3_TRANSITION, WPA3 }

object ManualHotspotValidation {
    enum class Error { EMPTY_NAME, LONG_NAME, INVALID_CHARACTER, PASSWORD_LENGTH }
    fun error(ssid: String, passphrase: String): Error? = null
}

fun isManualHotspotChannelCompatible(
    @Suppress("UNUSED_PARAMETER") band: ManualHotspotBand,
    @Suppress("UNUSED_PARAMETER") channel: Int,
): Boolean = true