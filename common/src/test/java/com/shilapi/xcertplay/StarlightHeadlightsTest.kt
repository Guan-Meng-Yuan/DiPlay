package com.shilapi.xcertplay

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class StarlightHeadlightsTest {
    @Test
    fun nightFromPropertyValue_readsFirstByte() {
        assertFalse(StarlightHeadlights.nightFromPropertyValue(byteArrayOf(0))!!)
        assertTrue(StarlightHeadlights.nightFromPropertyValue(byteArrayOf(1))!!)
        assertTrue(StarlightHeadlights.nightFromPropertyValue(byteArrayOf(2, 0))!!)
        assertFalse(StarlightHeadlights.nightFromPropertyValue(byteArrayOf(0, 1))!!)
    }

    @Test
    fun nightFromPropertyValue_acceptsScalars() {
        assertTrue(StarlightHeadlights.nightFromPropertyValue(true)!!)
        assertFalse(StarlightHeadlights.nightFromPropertyValue(false)!!)
        assertTrue(StarlightHeadlights.nightFromPropertyValue(1)!!)
        assertFalse(StarlightHeadlights.nightFromPropertyValue(0)!!)
        assertNull(StarlightHeadlights.nightFromPropertyValue(null))
        assertNull(StarlightHeadlights.nightFromPropertyValue(emptyArray<Any>()))
        assertEquals(true, StarlightHeadlights.nightFromPropertyValue(arrayOf(1.toByte())))
    }

    @Test
    fun positionLightsId_matchesStarlightFirmware() {
        assertEquals(0x23705085, StarlightHeadlights.POSITION_LIGHTS)
    }

    @Test
    fun lowBeamLightsId_matchesStarlightFirmware() {
        assertEquals(0x21705084, StarlightHeadlights.LOW_BEAM_LIGHTS)
        assertEquals(0x21405174, StarlightHeadlights.HEAD_LIGHT_SWITCH_STATE)
    }

    @Test
    fun themeNight_ignoresFlashWhileSwitchOff() {
        assertFalse(StarlightHeadlights.themeNight(lowBeamOn = true, switchState = 0))
        assertFalse(StarlightHeadlights.themeNight(lowBeamOn = false, switchState = 0))
    }

    @Test
    fun themeNight_ignoresPositionSwitchEvenIfLowBeamPulses() {
        assertFalse(StarlightHeadlights.themeNight(lowBeamOn = true, switchState = 2))
        assertFalse(StarlightHeadlights.themeNight(lowBeamOn = false, switchState = 2))
    }

    @Test
    fun themeNight_followsLowBeamForNearAndAuto() {
        assertTrue(StarlightHeadlights.themeNight(lowBeamOn = true, switchState = 1))
        assertFalse(StarlightHeadlights.themeNight(lowBeamOn = false, switchState = 1))
        assertTrue(StarlightHeadlights.themeNight(lowBeamOn = true, switchState = 3))
        assertFalse(StarlightHeadlights.themeNight(lowBeamOn = false, switchState = 3))
    }

    @Test
    fun themeNight_withoutSwitchFallsBackToLowBeam() {
        assertTrue(StarlightHeadlights.themeNight(lowBeamOn = true, switchState = null))
        assertFalse(StarlightHeadlights.themeNight(lowBeamOn = false, switchState = null))
    }

    @Test
    fun switchStateFromPropertyValue_readsScalarsAndBytes() {
        assertEquals(0, StarlightHeadlights.switchStateFromPropertyValue(0))
        assertEquals(1, StarlightHeadlights.switchStateFromPropertyValue(1))
        assertEquals(3, StarlightHeadlights.switchStateFromPropertyValue(3))
        assertEquals(2, StarlightHeadlights.switchStateFromPropertyValue(byteArrayOf(2)))
        assertNull(StarlightHeadlights.switchStateFromPropertyValue(null))
    }
}
