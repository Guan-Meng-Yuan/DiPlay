package com.shilapi.xcertplay.orchestration

/** Starlight has no instrument-cluster CarPlay map output. */
internal object DashboardMapEligibility {
    fun permits(
        @Suppress("UNUSED_PARAMETER") initialUrl: String?,
        @Suppress("UNUSED_PARAMETER") physicalOutputVisible: Boolean,
        @Suppress("UNUSED_PARAMETER") stream: Int,
        @Suppress("UNUSED_PARAMETER") uiShown: Boolean,
        @Suppress("UNUSED_PARAMETER") closed: Boolean,
    ): Boolean = false
}