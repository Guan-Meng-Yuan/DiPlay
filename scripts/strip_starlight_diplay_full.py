#!/usr/bin/env python3
"""Starlight: empty non-USB settings sections and remove dead connection/hotspot code."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DI = ROOT / "common/src/main/java/com/shilapi/xcertplay/DiPlayActivity.kt"


def delete_function(text: str, name: str) -> str:
    for prefix in ("private fun ", "internal fun ", "private suspend fun ", "override fun "):
        pattern = rf"\n    {re.escape(prefix)}{re.escape(name)}\("
        m = re.search(pattern, text)
        if not m:
            continue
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


def empty_filtered_section(text: str, section: str) -> str:
    needle = f"filteredSection(content, SettingsSection.{section},"
    idx = text.find(needle)
    if idx < 0:
        return text
    brace = text.find("{", idx)
    if brace < 0:
        return text
    depth = 0
    i = brace
    end = None
    while i < len(text):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                end = i + 1
                break
        i += 1
    if end is None:
        return text
    return text[:brace] + "{ _ -> }" + text[end:]


FUNCS = [
    "importCarHotspotConfig", "startupHotspotEligible", "resolveStartupHotspotCredentials",
    "writeCarHotspotToHeadUnit", "carHotspotConfigWorker", "storedCredentials",
    "startCarHotspotOnLaunch", "wifiDirectChannelControl", "wifiDirectChannelLabel",
    "wirelessHelp", "openBluetoothSettings", "showAmbientConfiguration", "carRhythmControl",
    "ambientConfigurationLabel", "navigationWheelControls", "chooseIphoneTitle",
    "probeVehicleData", "checkAdbState", "selectVehicleDataMode", "vehicleDataModeControls",
    "validateSavedVehicleConfigurationAutomatically", "runPendingAutomaticVehicleValidation",
    "cancelAutomaticVehicleValidationForUserOperation", "vehicleDataSwitchesOn",
    "autoApplyPermissions", "openWriteSettingsAccess",
]


def main() -> None:
    text = DI.read_text()
    text = text.replace(
        """        SettingsCategory.CONNECTION to setOf(
            SettingsSection.CONNECTION_SETUP,
            SettingsSection.AUTOMATIC_CONNECTION,
            SettingsSection.USB_CONNECTION,
            SettingsSection.BYD_ADB,
            SettingsSection.PERMISSIONS_AND_HELP,
        ),""",
        """        SettingsCategory.CONNECTION to setOf(
            SettingsSection.CONNECTION_SETUP,
            SettingsSection.AUTOMATIC_CONNECTION,
            SettingsSection.USB_CONNECTION,
            SettingsSection.PERMISSIONS_AND_HELP,
        ),""",
    )
    text = text.replace(
        "SettingsCategory.NAVIGATION to setOf(SettingsSection.LOCATION, SettingsSection.BYD_NAVIGATION),",
        "SettingsCategory.NAVIGATION to setOf(SettingsSection.LOCATION),",
    )
    text = text.replace(
        """        SettingsCategory.ADVANCED to setOf(
            SettingsSection.CLUSTER_MAP,
            SettingsSection.LAUNCHER_BUBBLE,
            SettingsSection.EXPERIMENTAL_DISPLAY,
            SettingsSection.ADVANCED_MEDIA,
            SettingsSection.NAVIGATION_WHEEL,
            SettingsSection.AMBIENT_LIGHTING,
        ),""",
        """        SettingsCategory.ADVANCED to setOf(
            SettingsSection.LAUNCHER_BUBBLE,
            SettingsSection.EXPERIMENTAL_DISPLAY,
            SettingsSection.ADVANCED_MEDIA,
        ),""",
    )
    for section in ("CLUSTER_MAP", "AMBIENT_LIGHTING", "NAVIGATION_WHEEL", "BYD_NAVIGATION"):
        text = empty_filtered_section(text, section)
    text = re.sub(
        r"        // FCE head units show this card.*?\n        if \(bydNavigation \|\| BydOutputSettings\.fceClusterAvailable\(\)\) filteredSection\(content, SettingsSection\.BYD_NAVIGATION,.*?\n        \}\n",
        "",
        text,
        count=1,
        flags=re.DOTALL,
    )
    text = re.sub(r"        if \(settingsSectionFilter\?\.contains\(SettingsSection\.BYD_ADB\) != false\) bydAdbSettings\(content\)\n", "", text)
    text = re.sub(
        r"        filteredSection\(content, SettingsSection\.CONNECTION_SETUP,\n"
        r"            getString\(R\.string\.connection_setup\), R\.drawable\.ic_dp_connection\) \{ card ->.*?\n        \}\n",
        """        filteredSection(content, SettingsSection.CONNECTION_SETUP,
            getString(R.string.connection_setup), R.drawable.ic_dp_connection) { card ->
            card.addView(label(getString(R.string.plug_your_iphone_into_a_usb_data_port_allow_carplay_when_y), 16, MUTED))
            val mfiTargets = listOf(MfiTarget.LOCAL, MfiTarget.USB_CH341)
            val storedMfiTarget = AirPlayPersistence.loadMfiTarget(this)
            if (storedMfiTarget in mfiTargets) {
                choice(card, getString(R.string.mfi_certificate_signing_target), listOf(
                    getString(R.string.local_offline),
                    getString(R.string.usb_ch341),
                ), mfiTargets.indexOf(storedMfiTarget)) { index ->
                    val target = mfiTargets[index]
                    AirPlayPersistence.saveMfiTarget(this, target)
                    setupError = runCatching { DiPlayBootstrap.ensure(this, target) }.exceptionOrNull()?.let {
                        android.util.Log.e("DiPlaySetup", "CarPlay authentication could not be loaded", it)
                        getString(R.string.setup_error_auth)
                    }
                }
                card.addView(label(getString(R.string.settings_mfi_target_description), 14, MUTED))
            }
        }
""",
        text,
        count=1,
        flags=re.DOTALL,
    )
    text = re.sub(
        r"        filteredSection\(content, SettingsSection\.AUTOMATIC_CONNECTION,\n"
        r"            getString\(R\.string\.automatic_connection\), R\.drawable\.ic_dp_automation\) \{ card ->.*?\n        \}\n",
        """        filteredSection(content, SettingsSection.AUTOMATIC_CONNECTION,
            getString(R.string.automatic_connection), R.drawable.ic_dp_automation) { card ->
            toggle(card, getString(R.string.connect_when_diplay_opens), getString(R.string.default_connection_description), DiPlayPreferences.autoConnect(this)) { DiPlayPreferences.saveAutoConnect(this, it) }
        }
""",
        text,
        count=1,
        flags=re.DOTALL,
    )
    text = re.sub(
        r"            card\.addView\(button\(getString\(R\.string\.wireless_connection_help\), false\) \{ wirelessHelp\(\) \}, settingsButtonLayout\(\)\)\n",
        "",
        text,
    )
    text = re.sub(
        r"            card\.addView\(button\(chooseIphoneTitle\(\), false\) \{ choosePhone\(\) \}, settingsButtonLayout\(\)\)\n",
        "",
        text,
    )
    for fn in FUNCS:
        text = delete_function(text, fn)
    text = re.sub(r"    private var hotspotJoinControls: HotspotJoinControls\? = null\n", "", text)
    text = re.sub(r"    private var hotspotStartupResult: CarHotspotTethering\.Result\? = null\n", "", text)
    text = re.sub(r"    @Volatile private var startupHotspotCancelled = false\n", "", text)
    text = re.sub(r"    private var carHotspotConfigStatus: Int\? = null\n", "", text)
    text = re.sub(r"    private var importedCarHotspot: CarHotspotSavedCredentials\? = null\n", "", text)
    text = re.sub(r"    private var pendingCarHotspotSetup = false\n", "", text)
    text = re.sub(r"    private var setupStep = SetupGuide\.STEP_CAR\n", "", text)
    text = re.sub(r"        pendingCarHotspotSetup = savedInstanceState\?\.getBoolean\(\"pending_car_hotspot\"\) \?: false\n", "", text)
    text = re.sub(r"        setupStep = savedInstanceState\?\.getInt\(\"setup_step\"\) \?: SetupGuide\.STEP_CAR\n", "", text)
    text = re.sub(r"        outState\.putBoolean\(\"pending_car_hotspot\", pendingCarHotspotSetup\)\n", "", text)
    text = re.sub(r"        outState\.putInt\(\"setup_step\", setupStep\)\n", "", text)
    text = re.sub(
        r"            page == \"setup\" && setupStep > SetupGuide\.STEP_CAR -> setupStep--\n"
        r"            page == \"setup\" -> \{\n"
        r"                closeSetupGuide\(\)\n"
        r"                return\n"
        r"            \}\n",
        "",
        text,
    )
    text = re.sub(r"        if \(granted\) choosePhone\(\) else.*?\n", "", text)
    text = re.sub(
        r"            if \(DiPlayPreferences\.phoneAddress\(this\) == null\) choosePhone\(\)\n",
        "",
        text,
    )
    text = re.sub(r"                } else if \(enabled && DiPlayPreferences\.phoneAddress\(this\) == null\) choosePhone\(\)\n", "", text)
    text = re.sub(r"        if \(hotspotStartupResult == CarHotspotTethering\.Result\.PERMISSION_REQUIRED.*?\n            startCarHotspotOnLaunch\(\)\n        \}\n", "", text, flags=re.DOTALL)
    text = re.sub(r"            startCarHotspotOnLaunch\(\)\n", "", text)
    text = re.sub(r"                startupHotspotCancelled = true\n", "", text)
    text = re.sub(
        r"    // An opted-in connection prepares the hotspot in the controller instead of stopping at this reminder\.\n,\n"
        r"        permissions:",
        "    private fun adbToggle(parent: LinearLayout, title: Int, description: Int, read: () -> Boolean,\n"
        "        needsAdb: () -> Boolean = { true },\n        permissions:",
        text,
        count=1,
    )
    if "private fun requestAdbSwitchChange" not in text:
        text = text.replace(
            "        adbSwitches[title] = control to read\n    }\n\n\n    private fun updateAdbSwitches()",
            "        adbSwitches[title] = control to read\n    }\n\n"
            "    private fun requestAdbSwitchChange(@Suppress(\"UNUSED_PARAMETER\") permissions: List<CarHotspotSetup.Permission>, save: () -> Unit) {\n"
            "        if (adbSwitchChangePending || vehicleAdbWorkInProgress()) { updateAdbSwitches(); return }\n"
            "        save()\n    }\n\n\n    private fun updateAdbSwitches()",
        )
    for imp in [
        "import com.shilapi.xcertplay.network.CarHotspotConfigRead\n",
        "import com.shilapi.xcertplay.network.CarHotspotConfigWrite\n",
        "import com.shilapi.xcertplay.network.CarHotspotSavedCredentials\n",
        "import com.shilapi.xcertplay.network.CarHotspotSettings\n",
        "import com.shilapi.xcertplay.network.CarHotspotTethering\n",
        "import com.shilapi.xcertplay.network.HotspotCredentials\n",
        "import com.shilapi.xcertplay.orchestration.ManualHotspotSecurity\n",
        "import com.shilapi.xcertplay.orchestration.WirelessHotspotMode\n",
        "import com.shilapi.xcertplay.setup.SetupGuide\n",
        "import com.shilapi.xcertplay.hud.BydOutputSettings\n",
        "import com.shilapi.xcertplay.hud.BydVehicleCapabilities\n",
        "import com.shilapi.xcertplay.hud.BydVehicleFieldStore\n",
        "import com.shilapi.xcertplay.hud.BydVehicleProbeOutcome\n",
    ]:
        text = text.replace(imp, "")
    DI.write_text(text)
    print("strip_starlight_diplay_full done")


if __name__ == "__main__":
    main()