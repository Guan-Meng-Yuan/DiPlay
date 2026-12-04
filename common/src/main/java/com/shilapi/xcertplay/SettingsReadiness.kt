package com.shilapi.xcertplay

/** What the Settings overview tells the driver about the next connection, most urgent first. */
internal enum class SettingsReadiness {
    SETUP_ERROR, CONNECTED, CONNECTING, READY_USB;

    val needsAction: Boolean get() = this == SETUP_ERROR

    companion object {
        @Suppress("UNUSED_PARAMETER")
        fun of(
            setupError: Boolean,
            active: Boolean,
            running: Boolean,
            wireless: Boolean,
            phoneChosen: Boolean,
            hotspotSetupNeeded: Boolean = false,
        ) = when {
            setupError -> SETUP_ERROR
            active -> CONNECTED
            running -> CONNECTING
            else -> READY_USB
        }
    }
}