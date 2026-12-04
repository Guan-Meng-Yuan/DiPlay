package com.shilapi.xcertplay.network

enum class WirelessStartupFailure {
    HOTSPOT_NOT_READY,
    FIRST_TCP_TIMEOUT,
    HOTSPOT_CONFIGURATION,
    WIFI_DIRECT_BESIDE_HOTSPOT,
    BLUETOOTH_UNUSABLE,
    ;

    val retryable: Boolean get() = false
    val wifiResetRequired: Boolean get() = false
}