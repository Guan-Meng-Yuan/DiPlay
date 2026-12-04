package com.shilapi.xcertplay

import com.shilapi.xcertplay.airplay.AirPlayDisplayConfig
import com.shilapi.xcertplay.airplay.SafeAreaRect

object DiLink4ClusterDisplay {
    const val STREAM_WIDTH = 800
    const val STREAM_HEIGHT = 480
    fun streamConfig(
        @Suppress("UNUSED_PARAMETER") content: Any,
        @Suppress("UNUSED_PARAMETER") safeAreaRect: SafeAreaRect?,
        @Suppress("UNUSED_PARAMETER") smallWindow: Boolean,
    ): AirPlayDisplayConfig? = null
}