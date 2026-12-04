#!/usr/bin/env python3
"""Strip wireless CarPlay UI from common activity sources (USB wired only)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def patch_car_play_host(path: Path) -> None:
    text = path.read_text()
    replacements = [
        (
            r"import com\.shilapi\.xcertplay\.network\.WirelessStartupFailure\n"
            r"import com\.shilapi\.xcertplay\.network\.WirelessStartupPolicy\n",
            "",
        ),
        (
            r"import com\.shilapi\.xcertplay\.orchestration\.ManualHotspotBand\n"
            r"import com\.shilapi\.xcertplay\.orchestration\.ManualHotspotSecurity\n"
            r"import com\.shilapi\.xcertplay\.orchestration\.MfiTarget\n"
            r"import com\.shilapi\.xcertplay\.orchestration\.WirelessHotspotMode\n"
            r"import com\.shilapi\.xcertplay\.orchestration\.isManualHotspotChannelCompatible\n",
            "import com.shilapi.xcertplay.orchestration.MfiTarget\n",
        ),
        (
            r" \* the active AirPlay session, and drives the complete wired or wireless bring-up through\n",
            " * the active AirPlay session, and drives USB wired bring-up through\n",
        ),
        (
            r"        val hotspotStatus: HotspotStatus,\n",
            "",
        ),
        (
            r"    private val startupRetryBudget = WirelessStartupRetryBudget\(\)\n"
            r"    private var startupRetryStopped = false\n"
            r"    private var startupRetryButton: View\? = null\n"
            r"    private var startupFailureGeneration = -1\n",
            "",
        ),
        (
            r"    private var wifiRecoveryButton: View\? = null\n",
            "",
        ),
        (
            r"        wirelessBluetoothDeviceAddress = DiPlayPreferences\.phoneAddress\(this\),\n"
            r"        transport = if \(wirelessEnabled\) CarPlayTransport\.WIRELESS else CarPlayTransport\.WIRED,\n"
            r"        wirelessHotspotMode = wirelessHotspotMode,\n"
            r"        wifiP2pPreferredChannel = AirPlayPersistence\.loadWifiP2pPreferredChannel\(this\),\n"
            r"        manualHotspotSsid = manualHotspotSsid,\n"
            r"        manualHotspotPassphrase = manualHotspotPassphrase,\n"
            r"        manualHotspotBand = manualHotspotBand,\n"
            r"        manualHotspotChannel = manualHotspotChannel,\n"
            r"        manualHotspotSecurity = manualHotspotSecurity,\n"
            r"        manualHotspotInterface = manualHotspotInterface,\n"
            r"        existingWifiSsid = existingWifiSsid,\n"
            r"        existingWifiPassphrase = existingWifiPassphrase,\n"
            r"        existingWifiInterface = existingWifiInterface\.trim\(\)\.takeIf \{ it\.isNotEmpty\(\) \},\n",
            "        transport = CarPlayTransport.WIRED,\n",
        ),
        (
            r"    private val wirelessPermissions =\n"
            r"        registerForActivityResult\(ActivityResultContracts\.RequestMultiplePermissions\(\)\) \{\n"
            r"            awaitingWirelessPermissions = false\n"
            r"            wirelessPermissionsReady = hasRequiredWirelessPermissions\(\)\n"
            r"            appendLog\(\n"
            r"                if \(wirelessPermissionsReady\) \{\n"
            r"                    \"Wireless startup permissions granted\"\n"
            r"                \} else \{\n"
            r"                    \"Wireless startup permissions denied missing=\" \+\n"
            r"                        missingWirelessPermissions\(\)\.joinToString\(\",\"\) \{ it\.substringAfterLast\('\.'\) \}\n"
            r"                \},\n"
            r"            \)\n"
            r"            wirelessPermissionsRefused = !wirelessPermissionsReady\n"
            r"            showMissingWirelessPermission\(\)\n"
            r"            updateHotspotStatusBlock\(\)\n"
            r"            maybeStartCarPlay\(\)\n"
            r"        \}\n",
            "",
        ),
    ]
    for old, new in replacements:
        text, n = re.subn(old, new, text, count=1)
    # Remove wireless-related member variables block
    text = re.sub(
        r"    private var wirelessEnabled = false\n"
        r"    private var mfiTarget",
        "    private var mfiTarget",
        text,
        count=1,
    )
    text = re.sub(
        r"    private var wirelessPermissionsReady = false\n"
        r"    private var wirelessHotspotMode = WirelessHotspotMode\.WIFI_P2P\n"
        r"    private var manualHotspotSsid = \"\"\n"
        r"    private var existingWifiSsid = \"\"\n"
        r"    private var existingWifiPassphrase = \"\"\n"
        r"    private var existingWifiInterface = \"\"\n"
        r"    private var manualHotspotPassphrase = \"\"\n"
        r"    private var manualHotspotBand = ManualHotspotBand\.AUTO\n"
        r"    private var manualHotspotChannel = 0\n"
        r"    private var manualHotspotSecurity = ManualHotspotSecurity\.OPEN\n"
        r"    private var manualHotspotInterface = \"\"\n"
        r"    private var awaitingVpnConsent = false\n",
        "    private var awaitingVpnConsent = false\n",
        text,
        count=1,
    )
    text = re.sub(
        r"    private var awaitingWirelessPermissions = false\n"
        r"    private var wirelessPermissionsRefused = false\n",
        "",
        text,
        count=1,
    )
    text = re.sub(
        r"    private var hotspotStatus = HotspotStatus\(state = \"off\"\)\n",
        "",
        text,
        count=1,
    )
    text = re.sub(
        r"        wirelessPermissionsReady = !wirelessEnabled \|\| hasRequiredWirelessPermissions\(\)\n",
        "",
        text,
    )
    text = re.sub(
        r"    private fun loadConnectionSettings\(\) \{\n"
        r"        hideBydCallPopup = AirPlayPersistence\.loadHideBydCallPopup\(this\)\n"
        r"        wirelessEnabled = if \(WiredOnlyCarPlay\.ENABLED\) false else AirPlayPersistence\.loadWirelessEnabled\(this\)\n"
        r"        mfiTarget = AirPlayPersistence\.loadMfiTarget\(this\)\n.*?"
        r"        manualHotspotInterface = AirPlayPersistence\.loadManualHotspotInterface\(this\)\n"
        r"    \}",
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
        r"    private fun requestStartupPrerequisites\(\) \{\n"
        r"        if \(locationReportingEnabled && !locationPermissionAvailable\) \{\n"
        r"            requestLocationPermission\(\)\n"
        r"            return\n"
        r"        \}\n"
        r"        if \(wirelessEnabled\) \{\n"
        r"            requestWirelessPermissions\(\)\n"
        r"        \} else if \(!requestWiredPermissions\(\)\) \{\n"
        r"            requestVpnConsent\(\)\n"
        r"        \}\n"
        r"    \}",
        """    private fun requestStartupPrerequisites() {
        if (locationReportingEnabled && !locationPermissionAvailable) {
            requestLocationPermission()
            return
        }
        if (!requestWiredPermissions()) {
            requestVpnConsent()
        }
    }""",
        text,
        count=1,
    )
    # Remove wireless permission helpers
    text = re.sub(
        r"    private fun requestWirelessPermissions\(\) \{.*?\n    \}\n\n"
        r"    private fun hasRequiredWirelessPermissions\(\): Boolean =.*?\n\n"
        r"    private fun missingWirelessPermissions\(\): List<String> =.*?\n\n"
        r"    /\*\*.*?showMissingWirelessPermission\(\) \{\n.*?\n    \}\n\n"
        r"    private fun requiredWirelessPermissions\(\): List<String> =.*?\n\n",
        "",
        text,
        count=1,
        flags=re.DOTALL,
    )
    text = re.sub(
        r"        if \(isIphoneUsbAttachment\(intent\)\) \{\n"
        r"            if \(wirelessEnabled\) \{\n.*?\n            \} else if \(controller == null\) \{\n"
        r"                requestStartupPrerequisites\(\)\n"
        r"            \}\n"
        r"        \}",
        """        if (isIphoneUsbAttachment(intent) && controller == null) {
            requestStartupPrerequisites()
        }""",
        text,
        count=1,
        flags=re.DOTALL,
    )
    text = text.replace("StartupPhonePicker.coveredAutomaticQuestion = false\n", "")
    text = re.sub(
        r"        wirelessPermissionsReady = !wirelessEnabled \|\| hasRequiredWirelessPermissions\(\)\n"
        r"        showMissingWirelessPermission\(\)\n",
        "",
        text,
    )
    text = re.sub(
        r"                \} else if \(!granted && !awaitingVpnConsent && !wirelessEnabled\) \{",
        "                } else if (!granted && !awaitingVpnConsent) {",
        text,
    )
    # Settings menu wireless block
    text = re.sub(
        r"        val hotspotStatusView: TextView\n"
        r"        if \(WiredOnlyCarPlay\.ENABLED\) \{\n"
        r"            wirelessEnabled = false\n"
        r"            AirPlayPersistence\.saveWirelessEnabled\(this, false\)\n"
        r"            hotspotStatusView = menuText\(\"\", 16f, MENU_ACCENT\)\.also \{ it\.visibility = View\.GONE \}\n"
        r"        \} else \{.*?\n        \}\n\n",
        "",
        text,
        count=1,
        flags=re.DOTALL,
    )
    text = text.replace(
        "if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q && CarHotspotSetup.isBydHeadUnit(this))",
        "if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q && AdbClusterRouter.bydHeadUnit(this))",
    )
    text = re.sub(
        r"is CarPlayStatus\.Failed -> if \(status\.wifiResetRequired && !WiredOnlyCarPlay\.ENABLED\) \{",
        "is CarPlayStatus.Failed -> if (false) {",
        text,
    )
    path.write_text(text)


def simplify_di_play_home(text: str) -> str:
    # home() card: keep USB branch only
    pattern = (
        r"        homeCardTitle = label\(\n"
        r"            getString\(if \(WiredOnlyCarPlay\.ENABLED\) R\.string\.home_usb_carplay else R\.string\.wireless_carplay\),\n"
        r"            12, ACCENT, true,\n"
        r"        \)\.apply \{ letterSpacing = \.12f \}\n"
        r"        card\.addView\(homeCardTitle\)\n"
        r"        status = label\(getString\(R\.string\.ready_when_you_are\), 24, TEXT, true\)\.apply \{ setPadding\(0, dp\(10\), 0, dp\(16\)\) \}\n"
        r"        card\.addView\(status\)\n"
        r"        if \(WiredOnlyCarPlay\.ENABLED\) \{\n"
        r"            connectButton = homeButton\(getString\(R\.string\.connect_with_usb\), true\) \{\n"
        r"                if \(CarPlayBackgroundSession\.hasSession\(\)\) openProjection\(\)\n"
        r"                else connect\(false\)\n"
        r"            \}\n"
        r"            card\.addView\(connectButton, matchButton\(height = if \(compact\) 54 else 68\)\)\n"
        r"            homeConnectionHint = if \(compact\) null else label\(\n"
        r"                getString\(R\.string\.plug_your_iphone_into_a_usb_data_port_allow_carplay_when_y\),\n"
        r"                15, MUTED,\n"
        r"            \)\.apply \{ setPadding\(0, dp\(14\), 0, 0\) \}\n"
        r"            homeConnectionHint\?\.let\(card::addView\)\n"
        r"            homeLastProblem = label\(\"\", 15, MUTED\)\.apply \{ setPadding\(0, dp\(14\), 0, 0\) \}\.also\(card::addView\)\n"
        r"        \} else \{.*?\n        \}\n"
    )
    replacement = """        homeCardTitle = label(
            getString(R.string.home_usb_carplay),
            12, ACCENT, true,
        ).apply { letterSpacing = .12f }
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
    text, n = re.subn(pattern, replacement, text, count=1, flags=re.DOTALL)
    if n == 0:
        raise SystemExit("home() USB block not found")
    text = re.sub(
        r"        if \(!WiredOnlyCarPlay\.ENABLED\) \{\n"
        r"            right\.addView\(homeButton.*?\n"
        r"            else right\.addView\(space\(16\)\)\n"
        r"        \}\n",
        "",
        text,
        count=1,
        flags=re.DOTALL,
    )
    return text


def patch_di_play(path: Path) -> None:
    text = path.read_text()
    # Remove dead imports (wireless network / hotspot)
    for imp in [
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
    ]:
        text = re.sub(imp, "", text)
    text = simplify_di_play_home(text)
    text = text.replace("WiredOnlyCarPlay.ENABLED", "true")
    text = re.sub(r"if \(true\) ", "/* usb-only */ if (true) ", text)
    # Strip bluetooth auto-connect hooks in onCreate/onNewIntent
    text = re.sub(
        r"        handleWirelessRecovery\(\)\n"
        r"        if \(consumeBluetoothAutoConnectIntent\(intent\)\) \{\n.*?\n        \}\n",
        "",
        text,
        flags=re.DOTALL,
    )
    text = re.sub(
        r"    private fun consumeBluetoothAutoConnectIntent\(intent: Intent\): Boolean \{.*?\n    \}\n",
        "",
        text,
        count=1,
        flags=re.DOTALL,
    )
    text = text.replace("phoneChosen = !true && DiPlayPreferences.phoneAddress(this) != null,", "phoneChosen = false,")
    text = re.sub(
        r"    private fun connect\(wireless: Boolean\) = connect\(wireless, automatic = false\)\n\n"
        r"    /\*\* \[automatic\] is true when DiPlay starts CarPlay by itself, without a tap on Connect\. \*/\n"
        r"    private fun connect\(wireless: Boolean, automatic: Boolean\) \{.*?\n    \}\n",
        """    private fun connect(@Suppress("UNUSED_PARAMETER") wireless: Boolean) = connect()

    private fun connect() {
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
    path.write_text(text)


def main() -> None:
    patch_car_play_host(ROOT / "common/src/main/java/com/shilapi/xcertplay/CarPlayHostActivity.kt")
    patch_di_play(ROOT / "common/src/main/java/com/shilapi/xcertplay/DiPlayActivity.kt")
    print("Patched CarPlayHostActivity.kt and DiPlayActivity.kt")


if __name__ == "__main__":
    main()