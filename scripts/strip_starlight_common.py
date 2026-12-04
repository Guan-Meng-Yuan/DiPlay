#!/usr/bin/env python3
"""Strip BYD/cluster/wireless call sites for Starlight wired-only common module."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CLUSTER_STUBS = """
    // Starlight build: no instrument-cluster / DiLink / HUD outputs.
    private fun observeClusterPlayerSettings() = Unit
    private fun playerMode() = false
    private fun applyClusterTurnOverlay() = Unit
    private fun dismissClusterPresentation() = Unit
    private fun updateClusterMapShown() = Unit
    private fun ensureClusterPresentation() = Unit
    private fun clusterDisplayConfig(): AirPlayDisplayConfig? = null

"""


def delete_function(text: str, name: str) -> str:
    pattern = rf"\n    (?:private |internal )?fun {re.escape(name)}\("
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


def patch_air_play_persistence(path: Path) -> None:
    text = path.read_text()
    for imp in [
        "import com.shilapi.xcertplay.airplay.CarPlayClusterDisplay\n",
        "import com.shilapi.xcertplay.network.WifiP2pChannels\n",
        "import com.shilapi.xcertplay.orchestration.ManualHotspotBand\n",
        "import com.shilapi.xcertplay.orchestration.ManualHotspotSecurity\n",
        "import com.shilapi.xcertplay.orchestration.WirelessHotspotMode\n",
    ]:
        text = text.replace(imp, "")
    text = text.replace("CarPlayClusterDisplay.markerXPercents", "ClusterTurnCardOverlay.xPercents")
    text = text.replace("CarPlayClusterDisplay.markerYPercents", "ClusterTurnCardOverlay.yPercents")
    text = text.replace("CarPlayClusterDisplay.MARKER_STEP_PERCENT", "ClusterTurnCardOverlay.STEP_PERCENT")
    text = text.replace("CarPlayClusterDisplay.STREAM_SCALE_PERCENT", "100")
    text = text.replace("CarPlayClusterDisplay.scalePresets", "listOf(50, 75, 100)")
    text = text.replace("CarPlayClusterDisplay.horizontalSteps", "0..10")
    text = text.replace("CarPlayClusterDisplay.verticalSteps", "0..10")
    text = re.sub(
        r"    fun loadWirelessHotspotMode\(context: Context\): WirelessHotspotMode \{.*?\n    \}\n\n",
        "",
        text,
        count=1,
        flags=re.DOTALL,
    )
    text = re.sub(
        r"    fun saveWirelessHotspotMode\(context: Context, mode: WirelessHotspotMode\) \{.*?\n    \}\n\n",
        "",
        text,
        count=1,
        flags=re.DOTALL,
    )
    text = re.sub(
        r"    fun loadWifiP2pPreferredChannel\(context: Context\): Int =.*?\n    \}\n\n",
        "",
        text,
        count=1,
        flags=re.DOTALL,
    )
    text = re.sub(
        r"    fun saveWifiP2pPreferredChannel\(context: Context, channel: Int\) \{.*?\n    \}\n\n",
        "",
        text,
        count=1,
        flags=re.DOTALL,
    )
    for fn in [
        r"    fun loadManualHotspotBand\(context: Context\): ManualHotspotBand \{.*?\n    \}\n\n",
        r"    fun saveManualHotspotBand\(context: Context, band: ManualHotspotBand\) \{.*?\n    \}\n\n",
        r"    fun loadManualHotspotSecurity\(context: Context\): ManualHotspotSecurity \{.*?\n    \}\n\n",
        r"    fun saveManualHotspotSecurity\(context: Context, security: ManualHotspotSecurity\) \{.*?\n    \}\n\n",
    ]:
        text = re.sub(fn, "", text, count=1, flags=re.DOTALL)
    text = re.sub(
        r"    fun loadClusterContent\(context: Context\): CarPlayClusterDisplay\.Content =.*?\n    \}\n\n",
        "    fun loadClusterContent(context: Context): String = \"MAP\"\n\n",
        text,
        count=1,
        flags=re.DOTALL,
    )
    text = re.sub(
        r"    fun saveClusterContent\(context: Context, content: CarPlayClusterDisplay\.Content\) \{.*?\n    \}\n\n",
        "    @Suppress(\"UNUSED_PARAMETER\") fun saveClusterContent(context: Context, content: String) = Unit\n\n",
        text,
        count=1,
        flags=re.DOTALL,
    )
    path.write_text(text)


def patch_localized_options(path: Path) -> None:
    text = path.read_text()
    text = text.replace("import com.shilapi.xcertplay.orchestration.ManualHotspotValidation\n", "")
    text = re.sub(
        r"\ninternal fun DiLink51ClusterLayout\..*?\n\}\n",
        "\n",
        text,
        flags=re.DOTALL,
    )
    text = re.sub(
        r"\ninternal fun ManualHotspotValidation\.Error\.messageResource\(\): Int = when \(this\) \{.*?\n\}\n",
        "\n",
        text,
        flags=re.DOTALL,
    )
    text = re.sub(
        r"\ninternal fun com\.shilapi\.xcertplay\.hud\.BydOemClusterHold\.localizedLabel\(context: Context\): String =.*?\n\}\n",
        "\n",
        text,
        flags=re.DOTALL,
    )
    path.write_text(text)


def patch_car_play_host(path: Path) -> None:
    text = path.read_text()
    for imp in [
        r"import com\.shilapi\.xcertplay\.airplay\.CarPlayClusterDisplay\n",
        r"import com\.shilapi\.xcertplay\.transport\.BluetoothLinkCheck\n",
        r"import com\.shilapi\.xcertplay\.transport\.BluetoothRadioCheck\n",
    ]:
        text = re.sub(imp, "", text)
    text = text.replace("import com.shilapi.xcertplay.network.WirelessStartupFailure\n", "")
    text = text.replace("import com.shilapi.xcertplay.network.WirelessStartupPolicy\n", "")
    # Remove cluster member block through updateClusterMapShown
    m = re.search(
        r"    private var clusterPresentation: ClusterMapPresentation\? = null\n",
        text,
    )
    if m:
        end = text.find("    override fun onConfigurationChanged", m.start())
        if end > m.start():
            text = text[: m.start()] + CLUSTER_STUBS + text[end:]
    text = re.sub(
        r"    private val releaseIdleCluster = Runnable \{.*?\n    \}\n",
        "",
        text,
        count=1,
        flags=re.DOTALL,
    )
    text = text.replace("observeClusterPlayerSettings()", "// cluster removed")
    text = text.replace("observeClusterPlayerSettings()", "")
    text = re.sub(r"\s*observeClusterPlayerSettings\(\)\n", "\n", text)
    text = re.sub(
        r"        NavigationWidgetUpdater\.attach\(applicationContext\)\n",
        "",
        text,
    )
    text = re.sub(
        r"        com\.shilapi\.xcertplay\.hud\.BydNavigationOutputs\.refreshTurnOverlay\(\)\n",
        "",
        text,
    )
    text = re.sub(
        r"        com\.shilapi\.xcertplay\.hud\.BydNavigationOutputs\.onAppOpened.*?\n",
        "",
        text,
    )
    text = re.sub(
        r"        com\.shilapi\.xcertplay\.hud\.BydNavigationOutputs\.setTurnOverlayListener\(.*?\n",
        "",
        text,
    )
    text = re.sub(
        r"        com\.shilapi\.xcertplay\.hud\.BydNavigationOutputs\.setClusterNaviModeListener\(.*?\n",
        "",
        text,
    )
    text = re.sub(
        r"        mainHandler\.removeCallbacks\(refreshTurnOverlay\)\n"
        r"        mainHandler\.post\(refreshTurnOverlay\)\n",
        "",
        text,
    )
    text = re.sub(
        r"        showMissingWirelessPermission\(\)\n",
        "",
        text,
    )
    text = re.sub(
        r"        val followClusterUsage = .*?\n        \}\n",
        "",
        text,
        count=1,
        flags=re.DOTALL,
    )
    text = re.sub(
        r"        ensureClusterPresentation\(\)\n",
        "",
        text,
    )
    text = re.sub(
        r"        AirPlayPersistence\.overlaySettingsListener = \{ runOnUiThread \{ applyClusterTurnOverlay\(\) \} \}\n",
        "",
        text,
    )
    text = text.replace("wifiRecoveryButton = this", "")
    text = text.replace("startupRetryButton = this", "")
    text = re.sub(
        r"                    startupRetryBudget\.manualRetry\(\)\n",
        "",
        text,
    )
    text = re.sub(
        r"                    val firstFrame = startupRetryBudget\.firstFrame\(.*?\n",
        "                    val firstFrame = false\n",
        text,
    )
    text = re.sub(
        r"                    mainHandler\.postDelayed\(\{\n"
        r"                        if \(controllerGeneration == restartGeneration && activeAirPlaySession === session &&\n"
        r"                            !shuttingDown\.get\(\) && CarPlayBackgroundSession\.isOwner\(this@CarPlayHostActivity\) &&\n"
        r"                            startupRetryBudget\.resetIfStable\(session, android\.os\.SystemClock\.elapsedRealtime\(\)\)\) \{\n"
        r"                            appendLog\(\"wireless startup retry budget reset after stable video session\"\)\n"
        r"                        \}\n"
        r"                    \}, WirelessStartupPolicy\.STABLE_SESSION_MILLIS\)\n",
        "",
        text,
        flags=re.DOTALL,
    )
    text = re.sub(r"                    startupRetryBudget\.disconnected\(\)\n", "", text)
    text = re.sub(r"startupRetryBudget\.", "// retry ", text)
    text = re.sub(r"startupRetryStopped", "false", text)
    text = re.sub(r"ClusterActivityOutput\.[^\n]+\n", "", text)
    text = re.sub(
        r"    private var hotspotStatusView: TextView\? = null\n"
        r"    private var manualHotspotFields: View\? = null\n.*?"
        r"    private var manualHotspotErrorView: TextView\? = null\n",
        "",
        text,
        count=1,
        flags=re.DOTALL,
    )
    for fn in [
        "buildHotspotModeSection",
        "updateManualHotspotFields",
        "validateManualHotspotSettings",
        "hotspotModeLabel",
        "updateHotspotStatus",
        "updateHotspotStatusBlock",
        "wirelessNetworkSignature",
        "requestWirelessPermissions",
        "hasRequiredWirelessPermissions",
        "missingWirelessPermissions",
        "showMissingWirelessPermission",
        "requiredWirelessPermissions",
    ]:
        text = delete_function(text, fn)
    text = re.sub(
        r"    private fun loadConnectionSettings\(\) \{.*?\n    \}",
        """    private fun loadConnectionSettings() {
        hideBydCallPopup = AirPlayPersistence.loadHideBydCallPopup(this)
        mfiTarget = AirPlayPersistence.loadMfiTarget(this)
        mfiI2cPath = AirPlayPersistence.loadMfiI2cPath(this)
        remoteMfiServer = AirPlayPersistence.loadRemoteMfiServer(this)
        remoteMfiToken = AirPlayPersistence.loadRemoteMfiToken(this)
        locationReportingEnabled = AirPlayPersistence.loadLocationReportingEnabled(this)
    }""",
        text,
        count=1,
        flags=re.DOTALL,
    )
    text = re.sub(
        r"        AirPlayPersistence\.saveWirelessEnabled\(this, wirelessEnabled\)\n",
        "        AirPlayPersistence.saveWirelessEnabled(this, false)\n",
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
    text = text.replace(
        '"transport=${if (wirelessEnabled) "wireless" else "wired"}"',
        '"transport=wired"',
    )
    text = re.sub(r"wirelessEnabled", "false", text)
    text = re.sub(r"wirelessHotspotMode", "/*hotspot*/null", text)
    text = re.sub(r"WirelessHotspotMode\.\w+", "/*mode*/null", text)
    text = re.sub(r"ManualHotspotBand\.\w+", "/*band*/null", text)
    text = re.sub(r"ManualHotspotSecurity\.\w+", "/*sec*/null", text)
    text = re.sub(
        r"ConnectionFailureGuidance\.message\(failure, false, /\*hotspot\*/null\)",
        "ConnectionFailureGuidance.message(failure, false)",
        text,
    )
    path.write_text(text)


def patch_di_play(path: Path) -> None:
    text = path.read_text()
    for imp in [
        r"import com\.shilapi\.xcertplay\.airplay\.CarPlayClusterDisplay\n",
        r"import com\.shilapi\.xcertplay\.hud\.BydAdbAccess\n",
        r"import com\.shilapi\.xcertplay\.hud\.BydNavigationOutputs\n",
        r"import com\.shilapi\.xcertplay\.hud\.BydFieldSource\n",
        r"import com\.shilapi\.xcertplay\.hud\.BydOutputSettings\n",
        r"import com\.shilapi\.xcertplay\.hud\.BydVehicleCapabilities\n",
        r"import com\.shilapi\.xcertplay\.hud\.BydVehicleField\n",
        r"import com\.shilapi\.xcertplay\.hud\.BydVehicleFieldStore\n",
        r"import com\.shilapi\.xcertplay\.hud\.BydVehicleProbeOutcome\n",
        r"import com\.shilapi\.xcertplay\.network\.CarHotspotConfigRead\n",
        r"import com\.shilapi\.xcertplay\.network\.CarHotspotConfigWrite\n",
        r"import com\.shilapi\.xcertplay\.network\.CarHotspotSavedCredentials\n",
        r"import com\.shilapi\.xcertplay\.network\.CarHotspotSettings\n",
        r"import com\.shilapi\.xcertplay\.network\.CarHotspotTethering\n",
        r"import com\.shilapi\.xcertplay\.network\.HotspotCredentials\n",
        r"import com\.shilapi\.xcertplay\.network\.WifiChannelRanker\n",
        r"import com\.shilapi\.xcertplay\.network\.WifiDirectSupport\n",
        r"import com\.shilapi\.xcertplay\.network\.WifiP2pChannels\n",
        r"import com\.shilapi\.xcertplay\.orchestration\.ManualHotspotProvisioning\n",
        r"import com\.shilapi\.xcertplay\.orchestration\.ManualHotspotSecurity\n",
        r"import com\.shilapi\.xcertplay\.orchestration\.ManualHotspotValidation\n",
        r"import com\.shilapi\.xcertplay\.orchestration\.WirelessHotspotMode\n",
        r"import com\.shilapi\.xcertplay\.setup\.DiLinkGeneration\n",
        r"import com\.shilapi\.xcertplay\.setup\.SetupGuide\n",
    ]:
        text = re.sub(imp, "", text)
    text = text.replace(
        "com.shilapi.xcertplay.hud.BydNavigationOutputs.onAppOpened(applicationContext)\n",
        "",
    )
    for fn in [
        "openSetupGuide",
        "closeSetupGuide",
        "setupGuide",
        "setupTitle",
        "setupCarStep",
        "setupConnectionStep",
        "setupIphoneStep",
        "setupFeaturesStep",
        "setupBadges",
        "setupDoneStep",
        "bydAdbSettings",
        "renderBydAdbControls",
        "carHotspotOff",
        "carHotspotOffDialog",
        "carHotspotDetailsMissing",
        "clusterMusicControls",
        "clusterSpeedometerControls",
        "showClusterAccessSetup",
        "clusterSongSwitch",
        "showDefaultVehicleReadings",
        "displayedVehicleCapabilities",
        "localizedVehicleFields",
        "showVehicleProbeResults",
        "showVehicleDataSettings",
        "clusterSafeAreaControls",
        "openClusterSafeAreaEditor",
        "authorizeClusterRouting",
        "choosePhone",
        "wirelessLinkControls",
        "handleWirelessRecovery",
        "confirmWirelessReset",
        "wirelessHelp",
        "showStartupPhonePicker",
        "pickStartupPhone",
        "closeStartupPhonePicker",
        "stopStartupPhonePicker",
    ]:
        text = delete_function(text, fn)
    text = re.sub(r"    private var setupStep = SetupGuide\.STEP_CAR\n", "", text)
    text = re.sub(r"setupStep.*?\n", "", text)
    text = re.sub(r"pendingCarHotspotSetup.*?\n", "", text)
    text = re.sub(r"BydOutputSettings\.[^\n]+\n", "", text)
    text = re.sub(r"ClusterMusicSettings\.[^\n]+\n", "", text)
    text = re.sub(r"CarHotspotSetup\.[^\n]+\n", "", text)
    text = re.sub(r"WirelessHotspotMode\.[^\n]+\n", "", text)
    text = re.sub(r"AdbClusterRouter\.[^\n]+\n", "", text)
    text = re.sub(r"WifiChannelScanner\.[^\n]+\n", "", text)
    text = re.sub(r"PhoneBluetoothReceiver\.[^\n]+\n", "", text)
    text = re.sub(r"StartupPhonePicker\.[^\n]+\n", "", text)
    text = re.sub(r"DiLinkGeneration\.[^\n]+\n", "", text)
    text = re.sub(r"openSetupGuide\([^\)]*\)\n", "", text)
    text = re.sub(
        r"        val guideButton = button\(getString\(R\.string\.setup_guide\), false\) \{ openSetupGuide\(fromSettings = true\) \}\n",
        "",
        text,
    )
    text = re.sub(
        r"        homeCardTitle = label\(getString\(R\.string\.wireless_carplay\).*?\n        \}\n",
        """        homeCardTitle = label(getString(R.string.home_usb_carplay), 12, ACCENT, true).apply { letterSpacing = .12f }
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
""",
        text,
        count=1,
        flags=re.DOTALL,
    )
    path.write_text(text)


def main() -> None:
    patch_air_play_persistence(ROOT / "common/src/main/java/com/shilapi/xcertplay/AirPlayPersistence.kt")
    patch_localized_options(ROOT / "common/src/main/java/com/shilapi/xcertplay/LocalizedOptions.kt")
    patch_car_play_host(ROOT / "common/src/main/java/com/shilapi/xcertplay/CarPlayHostActivity.kt")
    patch_di_play(ROOT / "common/src/main/java/com/shilapi/xcertplay/DiPlayActivity.kt")
    print("strip_starlight_common done")


if __name__ == "__main__":
    main()