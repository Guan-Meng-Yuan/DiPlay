package com.shilapi.xcertplay

import android.content.Context

/** Settings lines for the diagnostic report header on Starlight builds. */
internal object DiagnosticSettingsReport {
    fun lines(context: Context): List<String> = listOf(
        callSettings(context),
        "Multi-window resolution: adapt_pip_resolution=${AirPlayPersistence.loadAdaptPipResolution(context)}",
        "ask_which_iphone=${DiPlayPreferences.askWhichIphone(context)}",
    )

    fun callSettings(context: Context): String =
        "Call settings: call_echo_cancellation=${AirPlayPersistence.loadCallEchoCancellation(context)} " +
            "phone_audio_route=false " +
            "call_speakerphone=${AirPlayPersistence.loadCallSpeakerphone(context)} " +
            "call_media_output=${AirPlayPersistence.loadCallMediaOutput(context)} " +
            "hide_byd_call_popup=${AirPlayPersistence.loadHideBydCallPopup(context)} " +
            "bt_suspend_during_carplay=${AirPlayPersistence.loadBtSuspendDuringCarplay(context)} " +
            "bt_suspend_delay_s=${AirPlayPersistence.loadBtSuspendDelaySeconds(context)}"
}