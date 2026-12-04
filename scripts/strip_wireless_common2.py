#!/usr/bin/env python3
"""Second pass: remove dead wireless functions and fix signatures."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def delete_function(text: str, name: str) -> str:
    pattern = rf"\n    private fun {re.escape(name)}\([^)]*\)[^{{]*\{{"
    m = re.search(pattern, text)
    if not m:
        return text
    start = m.start()
    i = m.end() - 1
    depth = 0
    while i < len(text):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[:start] + text[i + 1 :]
        i += 1
    return text


def patch_host(text: str) -> str:
    for fn in [
        "buildHotspotModeSection",
        "updateManualHotspotFields",
        "validateManualHotspotSettings",
        "hotspotModeLabel",
        "updateHotspotStatus",
        "updateHotspotStatusBlock",
        "wirelessNetworkSignature",
    ]:
        text = delete_function(text, fn)
    text = re.sub(
        r"    private var hotspotStatusView: TextView\? = null\n"
        r"    private var manualHotspotFields: View\? = null\n.*?"
        r"    private var existingWifiErrorView: TextView\? = null\n",
        "",
        text,
        count=1,
        flags=re.DOTALL,
    )
    text = re.sub(
        r"        this\.hotspotStatusView = hotspotStatusView\n        updateHotspotStatusBlock\(\)\n",
        "",
        text,
    )
    text = re.sub(
        r"        AirPlayPersistence\.saveWirelessEnabled\(this, wirelessEnabled\)\n"
        r"        AirPlayPersistence\.saveMfiTarget",
        "        AirPlayPersistence.saveWirelessEnabled(this, false)\n        AirPlayPersistence.saveMfiTarget",
        text,
    )
    text = re.sub(
        r"        AirPlayPersistence\.saveWirelessHotspotMode\(this, wirelessHotspotMode\)\n"
        r"        AirPlayPersistence\.saveExistingWifiCredentials.*?\n"
        r"        AirPlayPersistence\.saveManualHotspotInterface\(this, manualHotspotInterface\)\n",
        "",
        text,
        flags=re.DOTALL,
    )
    text = re.sub(
        r"        gestureFingerCount, wirelessEnabled, mfiTarget",
        "        gestureFingerCount, mfiTarget",
        text,
    )
    text = re.sub(
        r", wirelessHotspotMode, existingWifiSsid, existingWifiPassphrase, existingWifiInterface,\n"
        r"        manualHotspotSsid,\n"
        r"        manualHotspotPassphrase, manualHotspotBand, manualHotspotChannel, manualHotspotSecurity,",
        "",
        text,
    )
    text = re.sub(
        r"            hotspotStatus = hotspotStatus,\n",
        "",
        text,
    )
    text = re.sub(
        r"        hotspotStatus = baseline\.hotspotStatus\n        syncMfiSettingsControls\(\)\n"
        r"        updateManualHotspotFields\(\)\n",
        "        syncMfiSettingsControls()\n",
        text,
    )
    text = re.sub(
        r"        updateHotspotStatusBlock\(\)\n        updateResolutionMenu\(\)\n",
        "        updateResolutionMenu()\n",
        text,
    )
    text = re.sub(
        r'if \(wirelessNetworkSignature\(\) != menuWirelessNetworkSignature && !validateManualHotspotSettings\(\)\)',
        "if (false)",
        text,
    )
    text = re.sub(
        r'"transport=\$\{if \(wirelessEnabled\) "wireless" else "wired"\}"',
        '"transport=wired"',
        text,
    )
    text = re.sub(
        r"if \(failure != null\) text = getString\(ConnectionFailureGuidance\.message\(failure, wirelessEnabled, wirelessHotspotMode\)\)",
        "if (failure != null) text = getString(ConnectionFailureGuidance.message(failure, false))",
        text,
    )
    text = text.replace("private data class HotspotStatus(", "// removed HotspotStatus\n    @Suppress(\"unused\") private data class HotspotStatusStub(")
    return text


def patch_di_play(text: str) -> str:
    text = re.sub(
        r"    private fun currentReadiness\(\) = SettingsReadiness\.of\(\n"
        r"        setupError = setupError != null,\n"
        r"        active = CarPlayBackgroundSession\.active,\n"
        r"        running = CarPlayBackgroundSession\.hasSession\(\),\n"
        r"        wireless = AirPlayPersistence\.loadWirelessEnabled\(this\),\n"
        r"        phoneChosen = DiPlayPreferences\.phoneAddress\(this\) != null,\n"
        r"        hotspotSetupNeeded = AirPlayPersistence\.loadWirelessHotspotMode\(this\) == WirelessHotspotMode\.MANUAL &&\n"
        r"            carHotspotDetailsMissing\(\),\n"
        r"    \)",
        """    private fun currentReadiness() = SettingsReadiness.of(
        setupError = setupError != null,
        active = CarPlayBackgroundSession.active,
        running = CarPlayBackgroundSession.hasSession(),
        wireless = false,
        phoneChosen = true,
        hotspotSetupNeeded = false,
    )""",
        text,
    )
    text = re.sub(
        r"        val title = getString\(when \(state\) \{\n"
        r"            SettingsReadiness\.SETUP_ERROR, SettingsReadiness\.HOTSPOT_SETUP -> R\.string\.setup_needs_attention\n"
        r"            SettingsReadiness\.CONNECTED -> R\.string\.carplay_connected\n"
        r"            SettingsReadiness\.CONNECTING -> R\.string\.connecting_to_your_iphone\n"
        r"            SettingsReadiness\.CHOOSE_IPHONE -> R\.string\.settings_choose_iphone_title\n"
        r"            SettingsReadiness\.READY_WIRELESS, SettingsReadiness\.READY_USB -> R\.string\.ready\n"
        r"        \}\)",
        """        val title = getString(when (state) {
            SettingsReadiness.SETUP_ERROR -> R.string.setup_needs_attention
            SettingsReadiness.CONNECTED -> R.string.carplay_connected
            SettingsReadiness.CONNECTING -> R.string.connecting_to_your_iphone
            SettingsReadiness.READY_USB -> R.string.ready
        })""",
        text,
    )
    text = re.sub(
        r"        val detail = when \(state\) \{\n"
        r"            SettingsReadiness\.SETUP_ERROR -> setupError\.orEmpty\(\)\n"
        r"            SettingsReadiness\.HOTSPOT_SETUP -> getString\(R\.string\.save_the_name_and_password_from_the_car_s_hotspot_settings\)\n"
        r"            SettingsReadiness\.CONNECTED -> getString\(R\.string\.settings_ready_connected\)\n"
        r"            SettingsReadiness\.CONNECTING -> getString\(R\.string\.settings_connecting_description\)\n"
        r"            SettingsReadiness\.CHOOSE_IPHONE -> getString\(R\.string\.settings_choose_iphone_description\)\n"
        r"            SettingsReadiness\.READY_WIRELESS -> getString\(R\.string\.settings_ready_wireless, DiPlayPreferences\.phoneName\(this\)\)\n"
        r"            SettingsReadiness\.READY_USB -> getString\(R\.string\.settings_ready_usb\)\n"
        r"        \}",
        """        val detail = when (state) {
            SettingsReadiness.SETUP_ERROR -> setupError.orEmpty()
            SettingsReadiness.CONNECTED -> getString(R.string.settings_ready_connected)
            SettingsReadiness.CONNECTING -> getString(R.string.settings_connecting_description)
            SettingsReadiness.READY_USB -> getString(R.string.settings_ready_usb)
        }""",
        text,
    )
    text = re.sub(
        r"        val readinessAction = when \(state\) \{\n"
        r"            SettingsReadiness\.CHOOSE_IPHONE -> button\(getString\(R\.string\.settings_choose_iphone_action\), true\) \{\n"
        r"                choosePhone\(\)\n"
        r"            \}\n"
        r"            SettingsReadiness\.SETUP_ERROR, SettingsReadiness\.HOTSPOT_SETUP -> button\(getString\(R\.string\.open_connection_setup\), true\) \{\n"
        r"                openConnectionSetupFromSettings\(\)\n"
        r"            \}\n"
        r"            else -> null\n"
        r"        \}",
        """        val readinessAction = when (state) {
            SettingsReadiness.SETUP_ERROR -> button(getString(R.string.open_connection_setup), true) {
                openConnectionSetupFromSettings()
            }
            else -> null
        }""",
        text,
    )
    text = re.sub(
        r"            if \(/\* usb-only \*/ if \(true\) \) \{\n"
        r"                card\.addView\(label\(getString\(R\.string\.use_a_usb_data_cable_and_the_car_s_usb_data_port_unlock_yo\), 16, MUTED\)\)\n"
        r"                card\.addView\(button\(getString\(R\.string\.connect_with_usb\), true\) \{ connect\(false\) \}, settingsButtonLayout\(\)\)\n"
        r"            \} else \{\n"
        r"                card\.addView\(label\(getString\(R\.string\.choose_how_to_connect_follow_the_setup_steps_and_save_your\), 16, MUTED\)\)\n"
        r"                card\.addView\(button\(getString\(R\.string\.open_connection_setup\), false, ::openConnectionSetupFromSettings\), settingsButtonLayout\(\)\)\n"
        r"            \}\n",
        """            card.addView(label(getString(R.string.use_a_usb_data_cable_and_the_car_s_usb_data_port_unlock_yo), 16, MUTED))
            card.addView(button(getString(R.string.connect_with_usb), true) { connect(false) }, settingsButtonLayout())
""",
        text,
    )
    text = re.sub(
        r"            if \(!true\) \{\n"
        r"                toggle\(card, getString\(R\.string\.connect_when_iphone_bluetooth_connects\),.*?\n"
        r"            \}\n",
        "",
        text,
        count=1,
        flags=re.DOTALL,
    )
    text = re.sub(
        r"                needsAdb = \{ !true && CarHotspotSettings\.enabled\(this\) &&\n"
        r"                    AirPlayPersistence\.loadWirelessHotspotMode\(this\) == WirelessHotspotMode\.MANUAL \},\n"
        r"                permissions = \{ listOf\(CarHotspotSetup\.Permission\.BOOT_LAUNCH\) \}\) \{\n",
        "                needsAdb = { false },\n                permissions = { emptyList() }) {\n",
        text,
    )
    text = re.sub(
        r"            if \(!true\) \{\n"
        r"                card\.addView\(button\(chooseIphoneTitle\(\), false\) \{ choosePhone\(\) \}, settingsButtonLayout\(\)\)\n"
        r"                // Takes effect when wireless CarPlay next starts; a running session is not touched\.\n"
        r"                toggle\(card, getString\(R\.string\.settings_ask_which_iphone\), getString\(R\.string\.settings_ask_which_iphone_description\),\n"
        r"                    DiPlayPreferences\.askWhichIphone\(this\)\) \{ DiPlayPreferences\.saveAskWhichIphone\(this, it\) \}\n"
        r"            \}\n",
        "",
        text,
    )
    text = text.replace("CarHotspotSetup.isBydHeadUnit(this)", "AdbClusterRouter.bydHeadUnit(this)")
    for fn in [
        "wirelessLinkControls",
        "wifiDirectChannelControl",
        "wifiDirectChannelLabel",
        "carHotspotOff",
        "startCarHotspotOnLaunch",
        "hotspotResultText",
        "carHotspotOffDialog",
        "openCarWifiSettings",
        "hotspotError",
        "carHotspotDetailsMissing",
        "applyWirelessLink",
        "handleWirelessRecovery",
        "confirmWirelessReset",
        "wirelessHelp",
        "choosePhone",
        "pairedDevices",
        "closeStartupPhonePicker",
        "stopStartupPhonePicker",
        "showStartupPhonePicker",
        "pickStartupPhone",
    ]:
        text = delete_function(text, fn)
    text = re.sub(r"    private fun carHotspotSection\(.*?\n    \}\n", "", text, count=5, flags=re.DOTALL)
    text = re.sub(r"stopStartupPhonePicker\(\)\n", "", text)
    text = text.replace("StartupPhonePicker.coveredAutomaticQuestion = false\n", "")
    text = re.sub(
        r"        \} else \{\n            wirelessLinkControls\(card\)\n        \}\n",
        "        }\n",
        text,
    )
    text = re.sub(
        r"        if \(true\) \{\n            section\(content, getString\(R\.string\.settings_usb_connection\)\) \{ card ->.*?\n            return\n        \}\n        section\(content, getString\(R\.string\.s_1_choose_your_connection\)\) \{ card -> wirelessLinkControls\(card\) \}\n.*?\n        section\(content, getString\(R\.string\.prefer_a_cable\)\) \{ card ->.*?\n        \}\n",
        """        section(content, getString(R.string.settings_usb_connection)) { card ->
            card.addView(label(getString(R.string.use_a_usb_data_cable_and_the_car_s_usb_data_port_unlock_yo), 16, MUTED))
            card.addView(button(getString(R.string.connect_with_usb), true) { connect(false) }, matchButton(12, 60))
        }
""",
        text,
        count=1,
        flags=re.DOTALL,
    )
    return text


def main() -> None:
    host = ROOT / "common/src/main/java/com/shilapi/xcertplay/CarPlayHostActivity.kt"
    di = ROOT / "common/src/main/java/com/shilapi/xcertplay/DiPlayActivity.kt"
    host.write_text(patch_host(host.read_text()))
    di.write_text(patch_di_play(di.read_text()))
    print("pass 2 done")


if __name__ == "__main__":
    main()