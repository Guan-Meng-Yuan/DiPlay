package com.shilapi.xcertplay

import android.app.Activity
import android.os.Build
import android.view.View
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat
import kotlin.math.max

/**
 * The Starlight draws a left sidebar on top of a full-screen window and does not report that inset.
 * Keep DiPlay / CarPlay to the right of it. The bottom climate bar is hidden, so do not leave a gap
 * there. The top status bar is included only while it is actually showing (OEM often omits it from
 * WindowInsets).
 */
internal object StarlightScreenInset {
    private const val DEVICE = "spm8666p2_64_car"
    private const val SIDE_PX = 102
    private const val STATUS_PX = 96

    fun active(): Boolean = Build.DEVICE == DEVICE

    /** Permanent left dock width on Starlight; 0 elsewhere. */
    fun sidePx(): Int = if (active()) SIDE_PX else 0

    fun statusPx(activity: Activity): Int =
        if (active() && statusVisible(activity)) STATUS_PX else 0

    /**
     * Pads [root] for the OEM sidebar (and status bar when shown). Safe to call when another
     * insets listener will also run: prefer [sidePx]/[statusPx] inside that listener instead.
     */
    fun apply(activity: Activity, root: View) {
        if (!active()) return
        fun pad() {
            val top = statusPx(activity)
            if (root.paddingLeft == SIDE_PX && root.paddingTop == top &&
                root.paddingRight == 0 && root.paddingBottom == 0
            ) return
            root.setPadding(SIDE_PX, top, 0, 0)
        }
        pad()
        ViewCompat.setOnApplyWindowInsetsListener(root) { _, insets ->
            pad()
            insets
        }
        ViewCompat.requestApplyInsets(root)
    }

    /** Merge Starlight dock / status into a system-insets padding result. */
    fun mergePadding(
        activity: Activity,
        safeLeft: Int,
        safeTop: Int,
        safeRight: Int,
        safeBottom: Int,
    ): IntArray = intArrayOf(
        safeLeft + sidePx(),
        max(safeTop, statusPx(activity)),
        safeRight,
        safeBottom,
    )

    private fun statusVisible(activity: Activity): Boolean =
        ViewCompat.getRootWindowInsets(activity.window.decorView)
            ?.isVisible(WindowInsetsCompat.Type.statusBars()) == true
}
