package com.shilapi.xcertplay

import android.content.Context

object AdbClusterRouter {
    fun enabled(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun bydHeadUnit(@Suppress("UNUSED_PARAMETER") context: Context) = false
    var targetMissing: Boolean = true
    var missingProbes: Int = 0
    var missingSpanMillis: Long = 0
    fun report(@Suppress("UNUSED_PARAMETER") context: Context): String = "adb cluster: disabled"
}