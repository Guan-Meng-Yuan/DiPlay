package com.shilapi.xcertplay

import android.view.KeyEvent
import com.shilapi.xcertplay.orchestration.CarPlayCallCard
import org.junit.Assert.assertEquals
import org.junit.Test

class StarlightWheelKeyTest {
    @Test fun togglesPlayPauseWhenIdle() {
        assertEquals(
            StarlightWheelKey.Action.CONSUME,
            StarlightWheelKey.decide(347, KeyEvent.ACTION_DOWN, 0, call = null, hasSession = true),
        )
        assertEquals(
            StarlightWheelKey.Action.PLAY_PAUSE,
            StarlightWheelKey.decide(347, KeyEvent.ACTION_UP, 0, call = null, hasSession = true),
        )
    }

    @Test fun answersRingingCallAndEndsActiveCall() {
        val ringing = CarPlayCallCard(CarPlayCallCard.Phase.RINGING, "Caller")
        val active = CarPlayCallCard(CarPlayCallCard.Phase.ACTIVE, "Caller")
        val dialing = CarPlayCallCard(CarPlayCallCard.Phase.DIALING, "Caller")
        assertEquals(
            StarlightWheelKey.Action.ANSWER,
            StarlightWheelKey.decide(347, KeyEvent.ACTION_UP, 0, call = ringing, hasSession = true),
        )
        assertEquals(
            StarlightWheelKey.Action.END,
            StarlightWheelKey.decide(347, KeyEvent.ACTION_UP, 0, call = active, hasSession = true),
        )
        assertEquals(
            StarlightWheelKey.Action.END,
            StarlightWheelKey.decide(347, KeyEvent.ACTION_UP, 0, call = dialing, hasSession = true),
        )
    }

    @Test fun ignoresOtherKeysOrDisconnectedSession() {
        assertEquals(
            StarlightWheelKey.Action.PASS,
            StarlightWheelKey.decide(347, KeyEvent.ACTION_UP, 0, call = null, hasSession = false),
        )
        assertEquals(
            StarlightWheelKey.Action.PASS,
            StarlightWheelKey.decide(KeyEvent.KEYCODE_MEDIA_NEXT, KeyEvent.ACTION_UP, 0, call = null, hasSession = true),
        )
    }
}
