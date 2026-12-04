#!/usr/bin/env python3
"""Starlight (五菱 USB-only): strip DiPlayActivity dead wireless/BYD/cluster UI."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DI = ROOT / "common/src/main/java/com/shilapi/xcertplay/DiPlayActivity.kt"


def delete_function(text: str, name: str) -> str:
    for prefix in ("private fun ", "internal fun ", "private suspend fun "):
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


def patch_home(text: str) -> str:
    repl = """        homeCardTitle = label(getString(R.string.home_usb_carplay), 12, ACCENT, true).apply { letterSpacing = .12f }
        card.addView(homeCardTitle)
        status = label(getString(R.string.ready_when_you_are), 24, TEXT, true).apply { setPadding(0, dp(10), 0, dp(16)) }
        card.addView(status)
        connectButton = homeButton(getString(R.string.connect_with_usb), true) {
            if (CarPlayBackgroundSession.hasSession()) openProjection()
            else connect(false)
        }
        card.addView(connectButton, matchButton(height = if (compact) 54 else 68))
        homeConnectionHint = if (compact) null else label(
            getString(R.string.plug_your_iphone_into_a_usb_data_port_allow_carplay_when_y),
            15, MUTED,
        ).apply { setPadding(0, dp(14), 0, 0) }
        homeConnectionHint?.let(card::addView)
        homeLastProblem = label("", 15, MUTED).apply { setPadding(0, dp(14), 0, 0) }.also(card::addView)
"""
    pattern = (
        r"        homeCardTitle = label\(getString\(R\.string\.wireless_carplay\).*?"
        r"        card\.addView\(disconnectButton.*?\n"
    )
    text, n = re.subn(pattern, repl, text, count=1, flags=re.DOTALL)
    if n == 0:
        raise SystemExit("home() strip failed")
    text = re.sub(
        r"        right\.addView\(homeButton\(getString\(R\.string\.connect_with_usb\), false\) \{ connect\(false\) \}.*?\n"
        r"        else right\.addView\(space\(16\)\)\n",
        "        else right.addView(space(16))\n",
        text,
        count=1,
        flags=re.DOTALL,
    )
    return text


def patch_connect(text: str) -> str:
    return re.sub(
        r"    private fun connect\(wireless: Boolean\) = connect\(wireless, automatic = false\)\n\n"
        r"    /\*\* \[automatic\] is true when DiPlay starts CarPlay by itself, without a tap on Connect\. \*/\n"
        r"    private fun connect\(wireless: Boolean, automatic: Boolean\) \{.*?\n    \}\n",
        """    private fun connect(@Suppress("UNUSED_PARAMETER") wireless: Boolean) {
        WheelKeyServiceReset.cancelPendingRestart()
        if (setupError != null) { toast(setupError!!); return }
        val preferences = getSharedPreferences("diplay", MODE_PRIVATE)
        if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED && !preferences.getBoolean("notification_asked", false)) {
            preferences.edit().putBoolean("notification_asked", true).apply()
            notificationTransport = false
            notificationPermission.launch(Manifest.permission.POST_NOTIFICATIONS)
            return
        }
        val open = {
            AirPlayPersistence.saveWirelessEnabled(this, false)
            openProjection()
        }
        if (CarPlayBackgroundSession.hasSession()) CarPlayBackgroundSession.stop { runOnUiThread { open() } }
        else open()
    }
""",
        text,
        count=1,
        flags=re.DOTALL,
    )


def remove_imports(text: str) -> str:
    for imp in [
        r"import com\.shilapi\.xcertplay\.network\.CarHotspotConfigRead\n",
        r"import com\.shilapi\.xcertplay\.network\.CarHotspotConfigWrite\n",
        r"import com\.shilapi\.xcertplay\.network\.CarHotspotSavedCredentials\n",
        r"import com\.shilapi\.xcertplay\.network\.HotspotCredentials\n",
        r"import com\.shilapi\.xcertplay\.network\.WifiChannelRanker\n",
        r"import com\.shilapi\.xcertplay\.network\.WifiDirectSupport\n",
        r"import com\.shilapi\.xcertplay\.network\.WifiP2pChannels\n",
        r"import com\.shilapi\.xcertplay\.orchestration\.ManualHotspotProvisioning\n",
        r"import com\.shilapi\.xcertplay\.orchestration\.ManualHotspotValidation\n",
        r"import com\.shilapi\.xcertplay\.airplay\.CarPlayClusterDisplay\n",
        r"import com\.shilapi\.xcertplay\.media\.BydCarMusicRhythm\n",
        r"import com\.shilapi\.xcertplay\.HotspotJoinControls\n",
        r"import com\.shilapi\.xcertplay\.GeelyClusterProjection\n",
        r"import com\.shilapi\.xcertplay\.PhoneBluetoothReceiver\n",
        r"import com\.shilapi\.xcertplay\.WifiChannelScanner\n",
    ]:
        text = re.sub(imp, "", text)
    return text


FUNCS_TO_DELETE = [
    "openSetupGuide", "closeSetupGuide", "setupGuide", "setupTitle", "setupCarStep",
    "setupConnectionStep", "setupIphoneStep", "setupFeaturesStep", "setupBadges", "setupDoneStep",
    "bydAdbSettings", "renderBydAdbControls", "carHotspotOff", "carHotspotOffDialog",
    "carHotspotDetailsMissing", "clusterMusicControls", "clusterSpeedometerControls",
    "showClusterAccessSetup", "clusterSongSwitch", "showDefaultVehicleReadings",
    "displayedVehicleCapabilities", "localizedVehicleFields", "showVehicleProbeResults",
    "showVehicleDataSettings", "clusterSafeAreaControls", "openClusterSafeAreaEditor",
    "authorizeClusterRouting", "choosePhone", "wirelessLinkControls", "wifiDirectChannelControl",
    "wifiDirectChannelLabel", "startCarHotspotOnLaunch", "hotspotResultText", "openCarWifiSettings",
    "hotspotError", "applyWirelessLink", "handleWirelessRecovery", "confirmWirelessReset",
    "wirelessHelp", "showStartupPhonePicker", "pickStartupPhone", "closeStartupPhonePicker",
    "stopStartupPhonePicker", "clusterRouteConflict", "repairBootStart", "answeredByBydDecoy",
    "openBydScreen", "adbLinkStatusText", "requestAdbSwitchChange", "storedCredentials",
    "carHotspotSection", "connectionSetup", "openConnectionSetupFromSettings",
    "dilinkLabel", "chooseIphoneTitle", "markerStepLabel", "carHotspotConfigWorker",
    "openWriteSettingsAccess", "consumeBluetoothAutoConnectIntent",
]


def main() -> None:
    text = DI.read_text()
    text = remove_imports(text)
    text = patch_home(text)
    text = patch_connect(text)
    text = text.replace(
        "com.shilapi.xcertplay.hud.BydNavigationOutputs.onAppOpened(applicationContext)\n", ""
    )
    for fn in FUNCS_TO_DELETE:
        text = delete_function(text, fn)
    text = re.sub(r"    private var setupStep = SetupGuide\.STEP_CAR\n", "", text)
    text = re.sub(r"    private var pendingCarHotspotSetup = false\n", "", text)
    text = re.sub(
        r"        val guideButton = button\(getString\(R\.string\.setup_guide\), false\) \{ openSetupGuide\(fromSettings = true\) \}\n",
        "",
        text,
    )
    text = re.sub(
        r"        GeelyClusterProjection\.[^\n]+\n", "", text
    )
    text = re.sub(
        r"        registerReceiver\([^)]*PhoneBluetoothReceiver[^)]*\)[^\n]*\n", "", text
    )
    text = re.sub(
        r"        handleWirelessRecovery\(\)\n", "", text
    )
    text = re.sub(
        r"        if \(consumeBluetoothAutoConnectIntent\(intent\)\) \{.*?\n        \}\n",
        "",
        text,
        flags=re.DOTALL,
    )
    DI.write_text(text)
    print("strip_starlight_diplay done")


if __name__ == "__main__":
    main()