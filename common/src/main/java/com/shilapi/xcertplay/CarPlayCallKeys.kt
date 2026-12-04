package com.shilapi.xcertplay

import android.content.Context
import com.shilapi.xcertplay.orchestration.CarPlayController

/** Starlight uses [StarlightWheelKey] for call control; BYD hang-up broadcasts are not used. */
internal object CarPlayCallKeys {
    fun install(@Suppress("UNUSED_PARAMETER") context: Context) = Unit

    fun onKey(
        @Suppress("UNUSED_PARAMETER") context: Context,
        @Suppress("UNUSED_PARAMETER") keyCode: Int,
        @Suppress("UNUSED_PARAMETER") down: Boolean,
        @Suppress("UNUSED_PARAMETER") controller: CarPlayController? = null,
    ): Boolean = false
}