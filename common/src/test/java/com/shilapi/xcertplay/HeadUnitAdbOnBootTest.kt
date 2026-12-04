package com.shilapi.xcertplay

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class HeadUnitAdbOnBootTest {
    @Test fun keepsUsbAndNetworkAdbWithoutRestartingAnOpenWirelessSwitch() {
        val commands = HeadUnitAdbOnBoot.commands(wifiAlreadyEnabled = true)
        assertTrue(commands.contains("settings put global adb_enabled 1"))
        assertTrue(commands.contains("setprop persist.sys.usb.config adb"))
        assertTrue(commands.contains("setprop persist.sv.adb_debug 1"))
        assertTrue(commands.contains("setprop persist.adb.tcp.port 5557"))
        assertFalse(commands.contains("setprop sys.wifiadb.enable true"))
    }

    @Test fun opensTheWirelessSwitchOnlyWhenItIsOff() {
        assertEquals("setprop sys.wifiadb.enable true", HeadUnitAdbOnBoot.commands(wifiAlreadyEnabled = false).last())
    }
}
