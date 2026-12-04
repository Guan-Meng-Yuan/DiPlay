package com.shilapi.xcertplay.settings

import android.content.Context
import com.shilapi.xcertplay.host.R
import com.shilapi.xcertplay.orchestration.MfiTarget

object ConnectionSettingsSection {

    fun createMfiTargetChoice(
        context: Context,
        selected: MfiTarget,
        theme: SettingsTheme = SettingsTheme.OVERLAY,
        onSelected: (MfiTarget) -> Unit,
    ): SettingsWidgets.ChoiceRowResult<MfiTarget> = SettingsWidgets.createChoiceRow(
        context = context,
        label = context.getString(R.string.mfi_certificate_signing_target),
        options = listOf(
            MfiTarget.LOCAL to context.getString(R.string.local_offline),
            MfiTarget.USB_CH341 to context.getString(R.string.usb_ch341),
        ),
        selected = selected,
        theme = theme,
        onSelected = onSelected,
    )
}