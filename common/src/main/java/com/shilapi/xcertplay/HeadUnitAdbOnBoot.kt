package com.shilapi.xcertplay

import android.content.Context
import com.shilapi.xcertplay.adb.AdbKeys
import com.shilapi.xcertplay.adb.LocalAdb

/**
 * Keeps network ADB on port 5557 across a head-unit restart and leaves the USB OTG port in host
 * mode. On the Starlight that port is the only one: device mode is USB debugging to a computer and
 * hides a plugged-in iPhone. The Desay wireless switch is [WIFI_SWITCH]. Setting it restarts adbd,
 * so it is sent only when that switch is off. Turning the DiPlay option off does not close ADB.
 */
object HeadUnitAdbOnBoot {
    const val PORT = 5557
    private const val PREFS = "diplay_head_unit_adb"
    private const val KEY_ENABLED = "enabled"
    private const val WIFI_SWITCH = "setprop sys.wifiadb.enable true"

    fun enabled(context: Context): Boolean =
        context.applicationContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            .getBoolean(KEY_ENABLED, false)

    fun save(context: Context, enabled: Boolean) {
        context.applicationContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            .edit()
            .putBoolean(KEY_ENABLED, enabled)
            .apply()
    }

    internal fun commands(wifiAlreadyEnabled: Boolean): List<String> = buildList {
        add("settings put global adb_enabled 1")
        add("setprop persist.sys.usb.config adb")
        add("setprop persist.sv.adb_debug 0")
        add("setprop persist.adb.tcp.port $PORT")
        add("setprop persist.sys.wifiadb.enable true")
        if (!wifiAlreadyEnabled) add(WIFI_SWITCH)
    }

    /** Writes the switches through an already approved local ADB connection. Does not ask for a new key. */
    fun apply(context: Context): LocalAdb.Access {
        if (!enabled(context)) return LocalAdb.Access.UNREACHABLE
        return LocalAdb(AdbKeys.load(context.applicationContext)).use { adb ->
            if (adb.connect(mayAsk = false) != LocalAdb.Access.READY) return@use LocalAdb.Access.UNREACHABLE
            val wifi = adb.shell("getprop sys.wifiadb.enable")?.trim() == "true"
            val commands = commands(wifi)
            commands.forEachIndexed { index, command ->
                val output = adb.shell(command, 8_000)
                // The wireless switch restarts adbd, so the last command may drop this connection.
                if (output == null && index != commands.lastIndex) return@use LocalAdb.Access.UNREACHABLE
            }
            LocalAdb.Access.READY
        }
    }

    fun keepTrying(context: Context, attempts: Int = 8, pauseMillis: Long = 3_000) {
        val app = context.applicationContext
        repeat(attempts) { attempt ->
            if (!enabled(app)) return
            if (apply(app) == LocalAdb.Access.READY) return
            if (attempt != attempts - 1) Thread.sleep(pauseMillis)
        }
    }
}
