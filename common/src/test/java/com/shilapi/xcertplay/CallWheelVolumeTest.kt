package com.shilapi.xcertplay

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class CallWheelVolumeTest {
    @Test fun phoneBusOwnsVolumeUnlessCallPlaysAsMedia() {
        assertTrue(callUsesPhoneVolume(mediaOutput = false, carPhoneAudio = false, bluetoothPausedByUs = false))
        assertTrue(callUsesPhoneVolume(mediaOutput = false, carPhoneAudio = true, bluetoothPausedByUs = false))
        assertTrue(callUsesPhoneVolume(mediaOutput = true, carPhoneAudio = true, bluetoothPausedByUs = false))
        assertFalse(callUsesPhoneVolume(mediaOutput = true, carPhoneAudio = false, bluetoothPausedByUs = false))
        // Car phone audio owns the phone bus even while DiPlay has paused Bluetooth.
        assertTrue(callUsesPhoneVolume(mediaOutput = false, carPhoneAudio = true, bluetoothPausedByUs = true))
        assertTrue(callUsesPhoneVolume(mediaOutput = true, carPhoneAudio = true, bluetoothPausedByUs = true))
        // Non-Starlight: BT pause remaps call (and wheel volume) to media.
        assertFalse(callUsesPhoneVolume(mediaOutput = false, carPhoneAudio = false, bluetoothPausedByUs = true))
        // Starlight: BT pause must not remap; only the media-output setting does.
        assertTrue(
            callUsesPhoneVolume(
                mediaOutput = false,
                carPhoneAudio = false,
                bluetoothPausedByUs = true,
                bluetoothPauseRemapsCallToMedia = false,
            ),
        )
        assertFalse(
            callUsesPhoneVolume(
                mediaOutput = true,
                carPhoneAudio = false,
                bluetoothPausedByUs = true,
                bluetoothPauseRemapsCallToMedia = false,
            ),
        )
    }
}
