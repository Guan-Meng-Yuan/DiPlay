package com.shilapi.xcertplay.hud

import android.content.Context
import com.shilapi.xcertplay.transport.EvChargingConnectors

/** Starlight: BYD HUD/vehicle outputs are not used. */
object BydOutputSettings {
    fun available(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun enabled(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun setEnabled(@Suppress("UNUSED_PARAMETER") context: Context, @Suppress("UNUSED_PARAMETER") value: Boolean) = Unit
    fun fceClusterAvailable() = false
    fun fceCluster(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun setFceCluster(@Suppress("UNUSED_PARAMETER") context: Context, @Suppress("UNUSED_PARAMETER") value: Boolean) = Unit
    fun standaloneHudAvailable(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun hudSong(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun setHudSong(@Suppress("UNUSED_PARAMETER") context: Context, @Suppress("UNUSED_PARAMETER") value: Boolean) = Unit
    fun videoWhileParked(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun phoneAudioRoute(@Suppress("UNUSED_PARAMETER") context: Context) = 0
    fun setPhoneAudioRoute(@Suppress("UNUSED_PARAMETER") context: Context, @Suppress("UNUSED_PARAMETER") route: Int) = Unit
    fun phoneAudioRouteApps(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun setPhoneAudioRouteApps(@Suppress("UNUSED_PARAMETER") context: Context, @Suppress("UNUSED_PARAMETER") value: Boolean) = Unit
    fun oemClusterHold(@Suppress("UNUSED_PARAMETER") context: Context) = BydOemClusterHold.OFF
    fun setOemClusterHold(@Suppress("UNUSED_PARAMETER") context: Context, @Suppress("UNUSED_PARAMETER") hold: BydOemClusterHold) = Unit
    fun projectionShapeAvailable(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun clusterProjectionShape(@Suppress("UNUSED_PARAMETER") context: Context) = 0
    fun setClusterProjectionShape(@Suppress("UNUSED_PARAMETER") context: Context, @Suppress("UNUSED_PARAMETER") shape: Int) = Unit
    fun clusterStreamPause(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun setClusterStreamPause(@Suppress("UNUSED_PARAMETER") context: Context, @Suppress("UNUSED_PARAMETER") value: Boolean) = Unit
    fun carPlayCalls(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun setCarPlayCalls(@Suppress("UNUSED_PARAMETER") context: Context, @Suppress("UNUSED_PARAMETER") value: Boolean) = Unit
    fun carPlayCallControls(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun setCarPlayCallControls(@Suppress("UNUSED_PARAMETER") context: Context, @Suppress("UNUSED_PARAMETER") value: Boolean) = Unit
    fun clusterSong(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun setClusterSong(@Suppress("UNUSED_PARAMETER") context: Context, @Suppress("UNUSED_PARAMETER") value: Boolean) = Unit
    fun clusterSongGate(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun setClusterSongGate(@Suppress("UNUSED_PARAMETER") context: Context, @Suppress("UNUSED_PARAMETER") value: Boolean) = Unit
    fun clusterSongOnChange(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun setClusterSongOnChange(@Suppress("UNUSED_PARAMETER") context: Context, @Suppress("UNUSED_PARAMETER") value: Boolean) = Unit
    fun legacyVehicleProbe(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun batteryToIphone(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun wheelSpeedToIphone(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun setBatteryToIphone(@Suppress("UNUSED_PARAMETER") context: Context, @Suppress("UNUSED_PARAMETER") value: Boolean) = Unit
    fun setWheelSpeedToIphone(@Suppress("UNUSED_PARAMETER") context: Context, @Suppress("UNUSED_PARAMETER") value: Boolean) = Unit
    fun batteryToIphoneActive(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun wheelSpeedToIphoneActive(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun videoWhileParkedActive(@Suppress("UNUSED_PARAMETER") context: Context) = false
    fun chargingConnectors(@Suppress("UNUSED_PARAMETER") context: Context) = EvChargingConnectors.CCS2_TYPE2
    fun standaloneHudDiagnosticReport(@Suppress("UNUSED_PARAMETER") context: Context) = ""
}

enum class BydOemClusterHold { OFF, COMPONENT, PACKAGE }