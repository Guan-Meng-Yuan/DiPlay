package com.shilapi.xcertplay.airplay

object CarPlayClusterDisplay {
    enum class Content { MAP, TURN_CARD, SPEEDOMETER }
    const val STREAM_SCALE_PERCENT = 100
    const val MARKER_STEP_PERCENT = 1
    val markerXPercents = ClusterTurnCardOverlay.xPercents
    val markerYPercents = ClusterTurnCardOverlay.yPercents
    val scalePresets = listOf(50, 75, 100)
    val horizontalSteps = 0..10
    val verticalSteps = 0..10
    val VIRTUAL_SAFE_AREA_PERCENT = 0
    fun usesCustomTurnCard(@Suppress("UNUSED_PARAMETER") content: Any) = false
    fun config(
        @Suppress("UNUSED_PARAMETER") content: Any,
        @Suppress("UNUSED_PARAMETER") scalePercent: Int = STREAM_SCALE_PERCENT,
        @Suppress("UNUSED_PARAMETER") safeAreaRect: SafeAreaRect? = null,
        @Suppress("UNUSED_PARAMETER") baseSafeArea: Int = VIRTUAL_SAFE_AREA_PERCENT,
        @Suppress("UNUSED_PARAMETER") smallWindow: Boolean = false,
        @Suppress("UNUSED_PARAMETER") markerXPercent: Int = 50,
        @Suppress("UNUSED_PARAMETER") markerYPercent: Int = 45,
    ): AirPlayDisplayConfig? = null
}