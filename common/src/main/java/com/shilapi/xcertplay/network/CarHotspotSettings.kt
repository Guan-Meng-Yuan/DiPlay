package com.shilapi.xcertplay.network

import android.content.Context
import com.shilapi.xcertplay.orchestration.WirelessHotspotMode

object CarHotspotSettings {
    fun enabled(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun shouldEnable(
        @Suppress("UNUSED_PARAMETER") context: Context,
        @Suppress("UNUSED_PARAMETER") automatic: Boolean,
        @Suppress("UNUSED_PARAMETER") mode: WirelessHotspotMode,
    ) = false
}