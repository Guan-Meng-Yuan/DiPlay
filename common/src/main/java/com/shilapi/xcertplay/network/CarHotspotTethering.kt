package com.shilapi.xcertplay.network

object CarHotspotTethering {
    enum class Result { READY, CANCELLED, PERMISSION_REQUIRED, FAILED }
    fun appStartSupported() = false
}