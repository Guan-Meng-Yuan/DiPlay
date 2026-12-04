package com.shilapi.xcertplay

import android.content.Context

object DiLink51ClusterLayout {
    enum class Theme { SCENARIO, MAP, SIMPLE }
    enum class Contrast { DEFAULT, LIGHT, DARK }
    fun supported() = false
    fun automatic(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun theme(@Suppress("UNUSED_PARAMETER") context: Context) = Theme.MAP
}