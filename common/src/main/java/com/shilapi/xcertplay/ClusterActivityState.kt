package com.shilapi.xcertplay

object ClusterActivityState {
    data class Snapshot(val theme: DiLink51ClusterLayout.Theme?, val mapVisible: Boolean, val smallWindow: Boolean = false)
    fun shouldReconnectSmallWindowStream(
        @Suppress("UNUSED_PARAMETER") previous: Snapshot,
        @Suppress("UNUSED_PARAMETER") current: Snapshot,
        @Suppress("UNUSED_PARAMETER") requested: Boolean?,
    ) = false
}