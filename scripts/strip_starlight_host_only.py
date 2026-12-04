#!/usr/bin/env python3
"""Starlight USB: strip CarPlayHostActivity wireless + cluster without breaking braces."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOST = ROOT / "common/src/main/java/com/shilapi/xcertplay/CarPlayHostActivity.kt"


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


CLUSTER_FUNCS = [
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
    "ensureClusterPresentation",
    "applyClusterTurnOverlay",
    "dismissClusterPresentation",
    "updateClusterMapShown",
    "observeClusterPlayerSettings",
    "clusterDisplayConfig",
    "showMissingWirelessPermission",
    "requiredWirelessPermissions",
    "requestWirelessPermissions",
    "hasRequiredWirelessPermissions",
    "missingWirelessPermissions",
    "buildHotspotModeSection",
    "updateManualHotspotFields",
    "validateManualHotspotSettings",
    "hotspotModeLabel",
    "updateHotspotStatus",
    "updateHotspotStatusBlock",
    "wirelessNetworkSignature",
]

STUBS = """
    private fun observeClusterPlayerSettings() = Unit
    private fun playerMode() = false
    private fun ensureClusterPresentation() = Unit
    private fun applyClusterTurnOverlay() = Unit
    private fun dismissClusterPresentation() = Unit
    private fun updateClusterMapShown() = Unit
    private fun clusterDisplayConfig(): AirPlayDisplayConfig? = null
    private fun showCenterMap() = Unit

"""

ON_RESUME_PATCH = """        advancedAudioChannelMapping =
            advancedAudioChannelMappingSupported &&
                AirPlayPersistence.loadAdvancedAudioChannelMapping(this)
        if (!menuOpen) gestureFingerCount = AirPlayPersistence.loadSettingsGestureFingers(this)"""


def main() -> None:
    import strip_wireless_common as w1
    import strip_wireless_common2 as w2

    w1.patch_car_play_host(HOST)
    text = HOST.read_text()
    for imp in [
        "import com.shilapi.xcertplay.airplay.CarPlayClusterDisplay\n",
        "import com.shilapi.xcertplay.network.WirelessStartupFailure\n",
        "import com.shilapi.xcertplay.network.WirelessStartupPolicy\n",
        "import com.shilapi.xcertplay.transport.BluetoothLinkCheck\n",
        "import com.shilapi.xcertplay.transport.BluetoothRadioCheck\n",
        "import com.shilapi.xcertplay.DiLink51ClusterMonitor\n",
        "import com.shilapi.xcertplay.ClusterLaunchGate\n",
        "import com.shilapi.xcertplay.ClusterMapPresentation\n",
        "import com.shilapi.xcertplay.ClusterActivityOutput\n",
        "import com.shilapi.xcertplay.GeelyClusterDisplay\n",
        "import com.shilapi.xcertplay.NavigationWidgetUpdater\n",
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
        r"        NavigationWidgetUpdater\.attach\(applicationContext\)\n", "", text
    )
    text = re.sub(
        r"            com\.shilapi\.xcertplay\.hud\.BydNavigationOutputs\.[^\n]+\n", "", text
    )
    text = re.sub(
        r"    private var clusterMonitor: DiLink51ClusterMonitor\? = null\n", "", text
    )
    text = re.sub(
        r"    private val clusterLaunchGate = ClusterLaunchGate\(\)\n"
        r"    private val clusterLaunchTick = Runnable \{ onClusterLaunchTick\(\) \}\n",
        "",
        text,
    )
    text = re.sub(
        r"    private val releaseIdleCluster = Runnable \{.*?\n    \}\n",
        "    private val releaseIdleCluster = Runnable { }\n",
        text,
        count=1,
        flags=re.DOTALL,
    )
    text = re.sub(
        r"    private val clusterDisplayListener = object : android\.hardware\.display\.DisplayManager\.DisplayListener \{.*?\n    \}\n\n",
        "",
        text,
        count=1,
        flags=re.DOTALL,
    )
    text = re.sub(
        r"        getSystemService\(android\.hardware\.display\.DisplayManager::class\.java\)\n"
        r"            \?\.registerDisplayListener\(clusterDisplayListener, mainHandler\)\n",
        "",
        text,
    )
    text = re.sub(
        r"        clusterMonitor\?\.stop\(\)\n"
        r"        getSystemService\(android\.hardware\.display\.DisplayManager::class\.java\)\n"
        r"            \?\.unregisterDisplayListener\(clusterDisplayListener\)\n",
        "",
        text,
    )
    text = re.sub(r"\s*clusterMonitor\?\.stop\(\)\n", "\n", text)
    text = re.sub(r"        mainHandler\.removeCallbacks\(clusterLaunchTick\)\n", "", text)
    for fn in CLUSTER_FUNCS:
        text = delete_function(text, fn)
    text = re.sub(
        r"        wirelessPermissionsReady = !wirelessEnabled \|\| hasRequiredWirelessPermissions\(\)\n"
        r"        showMissingWirelessPermission\(\)\n"
        r"        advancedAudioChannelMapping =.*?"
        r"        if \(!menuOpen\) gestureFingerCount",
        "        " + ON_RESUME_PATCH.split("\n        if")[0].strip() + "\n        if",
        text,
        count=1,
        flags=re.DOTALL,
    )
    # Remove cluster follow-up block through gestureFingerCount if patch missed
    text = re.sub(
        r"        val followClusterUsage = DiLink51ClusterLayout\.automatic\(this\) \|\|.*?"
        r"        if \(!menuOpen\) gestureFingerCount",
        ON_RESUME_PATCH,
        text,
        count=1,
        flags=re.DOTALL,
    )
    text = re.sub(
        r"        ensureClusterPresentation\(\)\n"
        r"        AirPlayPersistence\.overlaySettingsListener = \{ runOnUiThread \{ applyClusterTurnOverlay\(\) \} \}\n"
        r"        com\.shilapi\.xcertplay\.hud\.BydNavigationOutputs\.setTurnOverlayListener\(clusterTurnOverlayListener\)\n"
        r"        mainHandler\.removeCallbacks\(refreshTurnOverlay\)\n"
        r"        mainHandler\.post\(refreshTurnOverlay\)\n",
        "",
        text,
    )
    text = text.replace(
        "        identification = Iap2IdentificationConfig(\n"
        "            name = \"DiPlay\",\n",
        "        identification = Iap2IdentificationConfig(\n"
        "            name = \"DiPlay\",\n",
    )
    text = re.sub(
        r"vehicleStatusEnabled = locationReportingEnabled && BydOutputSettings\.vehicleStatusEnabled\(this\),\n"
        r"            vehicleSpeedEnabled = locationReportingEnabled &&\n"
        r"                \(EcarxWheelSpeed\.present\(\) \|\| BydOutputSettings\.vehicleSpeedFromByd\(this\)\),",
        "vehicleStatusEnabled = false,\n"
        "            vehicleSpeedEnabled = locationReportingEnabled && EcarxWheelSpeed.present(),",
        text,
        count=1,
    )
    anchor = text.find("    // Hardware navigation belongs")
    if anchor > 0 and "private fun ensureClusterPresentation()" not in text[:anchor]:
        text = text[:anchor] + STUBS + text[anchor:]
    HOST.write_text(w2.patch_host(text))
    print("strip_starlight_host_only done")


if __name__ == "__main__":
    main()