#!/usr/bin/env python3
"""Safer Starlight strip: delete named functions only; do not bulk-remove member fields."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import strip_starlight_common as starlight  # noqa: E402
import strip_wireless_common as w1  # noqa: E402
import strip_wireless_common2 as w2  # noqa: E402


HOST_CLUSTER_FUNCS = [
    "effectiveClusterTheme",
    "onAdbNaviMode",
    "onClusterActivityState",
    "smallWindowActive",
    "clusterOutputReady",
    "launchClusterActivity",
    "scheduleClusterLaunchTick",
    "onClusterLaunchTick",
    "ensureDiLink51ClusterPresentation",
    "onClusterSurface",
    "showCenterMap",
    "onHomeScreenChanged",
]

HOST_CLUSTER_STUBS = """
    private fun observeClusterPlayerSettings() = Unit
    private fun playerMode() = false
    private fun ensureClusterPresentation() = Unit
    private fun applyClusterTurnOverlay() = Unit
    private fun dismissClusterPresentation() = Unit
    private fun updateClusterMapShown() = Unit
    private fun clusterDisplayConfig(): AirPlayDisplayConfig? = null

"""

DI_SETUP_FUNCS = [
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
    "carHotspotOffDialog",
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
    "wifiDirectChannelControl",
    "wifiDirectChannelLabel",
    "carHotspotOff",
    "startCarHotspotOnLaunch",
    "hotspotResultText",
    "openCarWifiSettings",
    "hotspotError",
    "carHotspotDetailsMissing",
    "applyWirelessLink",
    "handleWirelessRecovery",
    "confirmWirelessReset",
    "wirelessHelp",
    "showStartupPhonePicker",
    "pickStartupPhone",
    "closeStartupPhonePicker",
    "stopStartupPhonePicker",
    "clusterRouteConflict",
    "answeredByBydDecoy",
    "openBydScreen",
    "adbLinkStatusText",
    "requestAdbSwitchChange",
]


def patch_host_cluster(path: Path) -> None:
    text = path.read_text()
    for imp in [
        "import com.shilapi.xcertplay.airplay.CarPlayClusterDisplay\n",
        "import com.shilapi.xcertplay.network.WirelessStartupFailure\n",
        "import com.shilapi.xcertplay.network.WirelessStartupPolicy\n",
        "import com.shilapi.xcertplay.transport.BluetoothLinkCheck\n",
        "import com.shilapi.xcertplay.transport.BluetoothRadioCheck\n",
    ]:
        text = text.replace(imp, "")
    text = text.replace(
        "import com.shilapi.xcertplay.orchestration.ManualHotspotBand\n"
        "import com.shilapi.xcertplay.orchestration.ManualHotspotSecurity\n"
        "import com.shilapi.xcertplay.orchestration.MfiTarget\n"
        "import com.shilapi.xcertplay.orchestration.WirelessHotspotMode\n"
        "import com.shilapi.xcertplay.orchestration.isManualHotspotChannelCompatible\n",
        "import com.shilapi.xcertplay.orchestration.MfiTarget\n",
    )
    text = re.sub(
        r"    private val releaseIdleCluster = Runnable \{.*?\n    \}\n",
        "",
        text,
        count=1,
        flags=re.DOTALL,
    )
    text = re.sub(
        r"        NavigationWidgetUpdater\.attach\(applicationContext\)\n", "", text
    )
    text = re.sub(
        r"            com\.shilapi\.xcertplay\.hud\.BydNavigationOutputs\.[^\n]+\n", "", text
    )
    for fn in HOST_CLUSTER_FUNCS:
        text = starlight.delete_function(text, fn)
    # Replace clusterDisplayConfig body with null return only
    text = re.sub(
        r"    private fun clusterDisplayConfig\(\): AirPlayDisplayConfig\? \{.*?\n    \}\n",
        "    private fun clusterDisplayConfig(): AirPlayDisplayConfig? = null\n\n",
        text,
        count=1,
        flags=re.DOTALL,
    )
    if "private fun ensureClusterPresentation()" not in text:
        anchor = text.find("    private fun clusterDisplayConfig()")
        if anchor > 0:
            text = text[:anchor] + HOST_CLUSTER_STUBS + text[anchor:]
    text = re.sub(r"startupRetryBudget = WirelessStartupRetryBudget\(\)\n", "", text)
    text = re.sub(
        r"    private var startupRetryStopped = false\n"
        r"    private var startupRetryButton: View\? = null\n"
        r"    private var startupFailureGeneration = -1\n",
        "",
        text,
    )
    text = re.sub(r"\s*startupRetryBudget\.[^\n]+\n", "\n", text)
    text = re.sub(r"WirelessStartupPolicy\.[^\n]+\n", "", text)
    path.write_text(text)


def patch_di_play_home(text: str) -> str:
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
        r"        card\.addView\(homeButton\(getString\(R\.string\.choose_iphone\).*?\n"
    )
    text, n = re.subn(pattern, repl, text, count=1, flags=re.DOTALL)
    if n == 0:
        raise SystemExit("DiPlay home() block not found")
    text = re.sub(
        r"        right\.addView\(homeButton\(getString\(R\.string\.connect_with_usb\), false\) \{ connect\(false\) \}.*?\n"
        r"        else right\.addView\(space\(16\)\)\n",
        "        else right.addView(space(16))\n",
        text,
        count=1,
        flags=re.DOTALL,
    )
    return text


def patch_di_play(path: Path) -> None:
    text = path.read_text()
    for imp in [
        "import com.shilapi.xcertplay.airplay.CarPlayClusterDisplay\n",
        "import com.shilapi.xcertplay.hud.BydAdbAccess\n",
        "import com.shilapi.xcertplay.hud.BydNavigationOutputs\n",
        "import com.shilapi.xcertplay.hud.BydFieldSource\n",
        "import com.shilapi.xcertplay.hud.BydOutputSettings\n",
        "import com.shilapi.xcertplay.hud.BydVehicleCapabilities\n",
        "import com.shilapi.xcertplay.hud.BydVehicleField\n",
        "import com.shilapi.xcertplay.hud.BydVehicleFieldStore\n",
        "import com.shilapi.xcertplay.hud.BydVehicleProbeOutcome\n",
        "import com.shilapi.xcertplay.network.CarHotspotConfigRead\n",
        "import com.shilapi.xcertplay.network.CarHotspotConfigWrite\n",
        "import com.shilapi.xcertplay.network.CarHotspotSavedCredentials\n",
        "import com.shilapi.xcertplay.network.CarHotspotSettings\n",
        "import com.shilapi.xcertplay.network.CarHotspotTethering\n",
        "import com.shilapi.xcertplay.network.HotspotCredentials\n",
        "import com.shilapi.xcertplay.network.WifiChannelRanker\n",
        "import com.shilapi.xcertplay.network.WifiDirectSupport\n",
        "import com.shilapi.xcertplay.network.WifiP2pChannels\n",
        "import com.shilapi.xcertplay.orchestration.ManualHotspotProvisioning\n",
        "import com.shilapi.xcertplay.orchestration.ManualHotspotSecurity\n",
        "import com.shilapi.xcertplay.orchestration.ManualHotspotValidation\n",
        "import com.shilapi.xcertplay.orchestration.WirelessHotspotMode\n",
        "import com.shilapi.xcertplay.setup.DiLinkGeneration\n",
        "import com.shilapi.xcertplay.setup.SetupGuide\n",
    ]:
        text = text.replace(imp, "")
    text = text.replace(
        "com.shilapi.xcertplay.hud.BydNavigationOutputs.onAppOpened(applicationContext)\n", ""
    )
    for fn in DI_SETUP_FUNCS:
        text = starlight.delete_function(text, fn)
    text = re.sub(r"    private var setupStep = SetupGuide\.STEP_CAR\n", "", text)
    text = re.sub(
        r"    private var pendingCarHotspotSetup = false\n", "", text
    )
    text = re.sub(
        r"        val guideButton = button\(getString\(R\.string\.setup_guide\), false\) \{ openSetupGuide\(fromSettings = true\) \}\n",
        "",
        text,
    )
    text = patch_di_play_home(text)
    path.write_text(text)


def main() -> None:
    starlight.patch_air_play_persistence(
        ROOT / "common/src/main/java/com/shilapi/xcertplay/AirPlayPersistence.kt"
    )
    starlight.patch_localized_options(
        ROOT / "common/src/main/java/com/shilapi/xcertplay/LocalizedOptions.kt"
    )
    w1.patch_car_play_host(ROOT / "common/src/main/java/com/shilapi/xcertplay/CarPlayHostActivity.kt")
    patch_host_cluster(ROOT / "common/src/main/java/com/shilapi/xcertplay/CarPlayHostActivity.kt")
    host = (ROOT / "common/src/main/java/com/shilapi/xcertplay/CarPlayHostActivity.kt").read_text()
    (ROOT / "common/src/main/java/com/shilapi/xcertplay/CarPlayHostActivity.kt").write_text(
        w2.patch_host(host)
    )
    patch_di_play(ROOT / "common/src/main/java/com/shilapi/xcertplay/DiPlayActivity.kt")
    di = (ROOT / "common/src/main/java/com/shilapi/xcertplay/DiPlayActivity.kt").read_text()
    (ROOT / "common/src/main/java/com/shilapi/xcertplay/DiPlayActivity.kt").write_text(
        w2.patch_di_play(di)
    )
    print("strip_starlight_safe done")


if __name__ == "__main__":
    main()