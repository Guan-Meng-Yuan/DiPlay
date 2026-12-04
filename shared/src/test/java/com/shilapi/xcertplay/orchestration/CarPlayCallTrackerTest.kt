package com.shilapi.xcertplay.orchestration

import com.shilapi.xcertplay.iap2.message.Iap2Messages
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class CarPlayCallTrackerTest {
    @After fun clear() {
        CarPlayCallTracker.sessionEnded()
    }

    @Test fun tracksRingingThenActiveThenClearsOnDisconnect() {
        CarPlayCallTracker.onFrame(frame(status = 2, uuid = "call-1", name = "Alice"))
        assertEquals(CarPlayCallCard.Phase.RINGING, CarPlayCallTracker.current()?.phase)
        assertEquals("Alice", CarPlayCallTracker.current()?.name)

        CarPlayCallTracker.onFrame(frame(status = 4, uuid = "call-1", name = "Alice"))
        assertEquals(CarPlayCallCard.Phase.ACTIVE, CarPlayCallTracker.current()?.phase)

        CarPlayCallTracker.onFrame(frame(status = 0, uuid = "call-1", name = "Alice"))
        assertNull(CarPlayCallTracker.current())
    }

    @Test fun sessionEndedClearsStaleCall() {
        CarPlayCallTracker.onFrame(frame(status = 2, uuid = "call-2", name = "Bob"))
        CarPlayCallTracker.sessionEnded()
        assertNull(CarPlayCallTracker.current())
    }

    private fun frame(status: Int, uuid: String, name: String) =
        Iap2Messages.buildRaw(CarPlayCallState.CALL_STATE_UPDATE) {
            string(0, "+100")
            string(1, name)
            u8(2, status)
            string(4, uuid)
        }
}
