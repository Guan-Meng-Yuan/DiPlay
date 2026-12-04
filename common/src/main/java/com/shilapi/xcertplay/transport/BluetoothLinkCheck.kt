package com.shilapi.xcertplay.transport

import android.content.Context

object BluetoothLinkCheck {
    const val UNREAL_MARK = "unreal bluetooth"
    const val NO_SOCKETS_MARK = "no bluetooth sockets"
    fun check(@Suppress("UNUSED_PARAMETER") context: Context) = true
}