package com.shilapi.xcertplay

import android.view.Surface
import com.shilapi.xcertplay.hud.ClusterTurnGuidance

object ClusterActivityOutput {
    var mainTaskId: Int? = null
    var surface: Surface? = null
    fun stopForSettings() = Unit
    fun bind(@Suppress("UNUSED_PARAMETER") activity: CarPlayHostActivity, @Suppress("UNUSED_PARAMETER") taskId: Int, @Suppress("UNUSED_PARAMETER") onSurface: (Surface?) -> Unit) = Unit
    fun setStreamActive(@Suppress("UNUSED_PARAMETER") active: Boolean) = Unit
    fun hasConfirmedRoute() = false
    fun stop(@Suppress("UNUSED_PARAMETER") activity: CarPlayHostActivity) = Unit
    fun ensure(@Suppress("UNUSED_PARAMETER") activity: CarPlayHostActivity) = Unit
    fun setTurnCard(
        @Suppress("UNUSED_PARAMETER") guidance: ClusterTurnGuidance?,
        @Suppress("UNUSED_PARAMETER") x: Int,
        @Suppress("UNUSED_PARAMETER") y: Int,
        @Suppress("UNUSED_PARAMETER") size: Int,
        @Suppress("UNUSED_PARAMETER") opacity: Int,
        @Suppress("UNUSED_PARAMETER") night: Boolean,
    ) = Unit
}