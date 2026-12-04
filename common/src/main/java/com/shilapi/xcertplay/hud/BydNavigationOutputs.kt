package com.shilapi.xcertplay.hud

import android.content.Context
import android.view.Surface

object BydNavigationOutputs {
    fun onAppOpened(@Suppress("UNUSED_PARAMETER") context: Context) = Unit
    fun refreshTurnOverlay() = Unit
    fun setTurnOverlayListener(@Suppress("UNUSED_PARAMETER") listener: ((ClusterTurnGuidance?) -> Unit)?) = Unit
    fun setClusterNaviModeListener(@Suppress("UNUSED_PARAMETER") listener: ((BydClusterNaviMode?) -> Unit)?) = Unit
    fun setClusterMapShown(@Suppress("UNUSED_PARAMETER") shown: Boolean, mirrored: Boolean = false) = Unit
    fun carPlayCallsChanged(@Suppress("UNUSED_PARAMETER") enabled: Boolean) = Unit
    fun endNow() = Unit
    fun setDiagnosticHold(@Suppress("UNUSED_PARAMETER") hold: Boolean) = Unit
    fun wheelSpeed(@Suppress("UNUSED_PARAMETER") context: Context) = null
    fun batteryStatus(@Suppress("UNUSED_PARAMETER") context: Context) = BatteryStub
    fun clusterMapSignal(
        presentation: Boolean,
        confirmedRoute: Boolean,
        clusterSurface: Boolean,
        mirrors: Boolean,
        player: Boolean,
    ) = MapSignal(false, false)
    data class MapSignal(val shown: Boolean, val mirrored: Boolean)
    object BatteryStub { fun snapshot(): Any? = null }
}

class ClusterTurnGuidance
enum class BydClusterNaviMode { SMALL, FULL; val label get() = name }