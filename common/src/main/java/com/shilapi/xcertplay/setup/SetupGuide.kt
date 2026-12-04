package com.shilapi.xcertplay.setup

import android.content.Context

object SetupGuide {
    const val STEP_CAR = 0
    const val STEP_DONE = 3
    enum class Feature { BYD_NAVIGATION }
    data class Entry(val title: Int, val feature: Feature)
    fun seen(@Suppress("UNUSED_PARAMETER") context: Context) = true
    fun shouldOpenOnLaunch(seen: Boolean, @Suppress("UNUSED_PARAMETER") wireless: Boolean) = false
}