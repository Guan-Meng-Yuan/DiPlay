package com.shilapi.xcertplay

import android.app.Presentation
import android.content.Context
import android.view.Display
import android.view.Surface
import com.shilapi.xcertplay.hud.ClusterTurnGuidance

class ClusterMapPresentation(
    context: Context,
    display: Display,
    @Suppress("UNUSED_PARAMETER") theme: DiLink51ClusterLayout.Theme?,
    @Suppress("UNUSED_PARAMETER") onSurface: (Surface?) -> Unit,
) : Presentation(context, display) {
    companion object {
        const val TAG = "ClusterMapPresentation"
        fun findDisplay(@Suppress("UNUSED_PARAMETER") activity: CarPlayHostActivity, @Suppress("UNUSED_PARAMETER") theme: DiLink51ClusterLayout.Theme?): Display? = null
        fun describeDisplays(@Suppress("UNUSED_PARAMETER") activity: CarPlayHostActivity) = emptyList<String>()
        fun diagnosticReport(@Suppress("UNUSED_PARAMETER") context: Context) = "cluster map: disabled (USB-only build)"
    }
    var outputSurface: Surface? = null
    fun setMapVisible(@Suppress("UNUSED_PARAMETER") visible: Boolean) = Unit
    fun setStreamActive(@Suppress("UNUSED_PARAMETER") active: Boolean) = Unit
    fun setTurnCardOverlay(@Suppress("UNUSED_PARAMETER") x: Int, @Suppress("UNUSED_PARAMETER") y: Int, @Suppress("UNUSED_PARAMETER") size: Int) = Unit
    fun setTurnCardOpacity(@Suppress("UNUSED_PARAMETER") opacity: Int) = Unit
    fun setTurnCardNightMode(@Suppress("UNUSED_PARAMETER") night: Boolean) = Unit
    fun setTurnCardGuidance(@Suppress("UNUSED_PARAMETER") guidance: ClusterTurnGuidance?) = Unit
}