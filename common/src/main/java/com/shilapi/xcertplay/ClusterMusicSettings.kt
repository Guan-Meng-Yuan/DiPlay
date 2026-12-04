package com.shilapi.xcertplay

import android.content.Context

object ClusterMusicSettings {
    fun enabled(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun saveEnabled(@Suppress("UNUSED_PARAMETER") context: Context, @Suppress("UNUSED_PARAMETER") value: Boolean) = Unit
    fun permanent(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun savePermanent(@Suppress("UNUSED_PARAMETER") context: Context, @Suppress("UNUSED_PARAMETER") value: Boolean) = Unit
    fun showBorder(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun saveShowBorder(@Suppress("UNUSED_PARAMETER") context: Context, @Suppress("UNUSED_PARAMETER") value: Boolean) = Unit
    fun x(@Suppress("UNUSED_PARAMETER") context: Context) = 50
    fun y(@Suppress("UNUSED_PARAMETER") context: Context) = 50
    fun size(@Suppress("UNUSED_PARAMETER") context: Context) = 50
    fun save(@Suppress("UNUSED_PARAMETER") context: Context, @Suppress("UNUSED_PARAMETER") key: String, @Suppress("UNUSED_PARAMETER") percent: Int) = Unit
}