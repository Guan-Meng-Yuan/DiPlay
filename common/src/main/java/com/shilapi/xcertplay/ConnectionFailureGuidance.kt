package com.shilapi.xcertplay

import androidx.annotation.StringRes
import com.shilapi.xcertplay.host.R
import com.shilapi.xcertplay.orchestration.CarPlayStatus
import com.shilapi.xcertplay.orchestration.ConnectionFailureCause
import java.util.Locale

/** Suggested user action, never a diagnosis inferred from an arbitrary exception message. */
internal object ConnectionFailureGuidance {
    @StringRes
    fun message(
        failure: CarPlayStatus.Failed,
        @Suppress("UNUSED_PARAMETER") wireless: Boolean,
    ): Int {
        when (failure.knownCause) {
            ConnectionFailureCause.CHOSEN_IPHONE_NOT_PAIRED -> return R.string.connection_help_chosen_iphone_not_paired
            ConnectionFailureCause.NO_PAIRED_IPHONE -> return R.string.on_your_iphone_open_settings_bluetooth_and_pair_with_the_c
            ConnectionFailureCause.IPHONE_NOT_CHOSEN -> return R.string.connection_help_choose_iphone
            null -> Unit
            else -> Unit
        }
        val error = failure.message.lowercase(Locale.ROOT)
        if ("securityexception" in error || "lacks permission" in error) return R.string.connection_help_general
        if ("permission" in error || "denied" in error) return R.string.connection_help_permissions
        return if (listOf("usb", "ncm", "configuration", "iphone", "cable").any { it in error }) {
            R.string.connection_help_usb
        } else {
            R.string.connection_help_general
        }
    }

    @StringRes
    fun stage(cause: ConnectionFailureCause): Int = when (cause) {
        ConnectionFailureCause.CHOSEN_IPHONE_NOT_PAIRED -> R.string.chosen_iphone_not_paired
        ConnectionFailureCause.NO_PAIRED_IPHONE -> R.string.pair_your_iphone
        ConnectionFailureCause.IPHONE_NOT_CHOSEN -> R.string.choose_your_iphone
        else -> R.string.connection_help_general
    }
}