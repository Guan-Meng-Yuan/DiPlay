// SPDX-License-Identifier: AGPL-3.0-only
package com.shilapi.xcertplay

import com.shilapi.xcertplay.host.R

/** Wuling Starlight is the only supported car; the badge preset sent to the iPhone. */
enum class CarBrandBadge(
    val key: String,
    val labelRes: Int,
    val iconRawRes: Int,
) {
    WULING("wuling", R.string.settings_car_brand_wuling, R.raw.ic_car_wuling),
    ;

    companion object {
        fun fromKey(@Suppress("UNUSED_PARAMETER") key: String?): CarBrandBadge = WULING
    }
}