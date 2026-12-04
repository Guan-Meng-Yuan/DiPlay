package com.shilapi.xcertplay

import android.content.Context
import com.shilapi.xcertplay.adb.LocalAdb

object CarHotspotSetup {
    enum class Permission { HOTSPOT, BOOT_LAUNCH }
    fun isBydHeadUnit(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun check(@Suppress("UNUSED_PARAMETER") context: Context): LocalAdb.Access = LocalAdb.Access.UNREACHABLE
    fun grant(@Suppress("UNUSED_PARAMETER") context: Context, @Suppress("UNUSED_PARAMETER") permissions: List<Permission>): LocalAdb.Access =
        LocalAdb.Access.UNREACHABLE
    fun shouldStartOnLaunch(@Suppress("UNUSED_PARAMETER") context: Context, @Suppress("UNUSED_PARAMETER") hasSession: Boolean) = false
}