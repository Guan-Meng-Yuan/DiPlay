package com.shilapi.xcertplay

import android.app.UiModeManager
import android.content.BroadcastReceiver
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.ServiceConnection
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.util.Log
import java.lang.reflect.Proxy
import java.util.concurrent.CopyOnWriteArrayList

/**
 * Wuling Starlight night signal for CarPlay "跟随大灯".
 *
 * Primary source is the VHAL low-beam property (`ID_LOW_BEAM_LIGHTS` / `0x21705084`),
 * gated by `HEAD_LIGHT_SWITCH_STATE` (`0x21405174`). Drivers asked that:
 * - 示廓灯 alone must not flip LingPlay / system day-night — so we do **not** follow
 *   `ID_POSITION_LIGHTS` (`0x23705085`), even though SGMWSetting backlight does.
 * - 关灯打闪 (flash-to-pass while the stalk is off) must not flip theme either.
 *   Flash pulses low-beam/high-beam briefly while the switch stays `0`; we ignore those.
 * Auto headlights that turn low beam on (switch ≈ `3`) still drive night mode.
 * Older `HEADLAMP_ON/OFF` broadcasts remain as a fallback (also switch-gated);
 * `SIDELIGHT_*` is ignored.
 *
 * Reading the property needs `android.car.permission.CAR_EXTERIOR_LIGHTS` (signature|privileged),
 * so the Starlight debug build is installed as a priv-app. Without that permission CarPlay still
 * falls back to the last remembered state / system night.
 */
internal object StarlightHeadlights {
    private const val TAG = "StarlightHeadlights"
    const val ACTION_ON = "dsv.intent.action.carsignal.HEADLAMP_ON"
    const val ACTION_OFF = "dsv.intent.action.carsignal.HEADLAMP_OFF"
    const val ACTION_SIDE_ON = "dsv.intent.action.carsignal.SIDELIGHT_ON"
    const val ACTION_SIDE_OFF = "dsv.intent.action.carsignal.SIDELIGHT_OFF"

    /** Same id as `CarCabinManager.ID_POSITION_LIGHTS` (示廓灯; not used for theme). */
    const val POSITION_LIGHTS = 0x23705085

    /** Same id as `CarCabinManager.ID_LOW_BEAM_LIGHTS` — 近光 / 大灯 on this firmware. */
    const val LOW_BEAM_LIGHTS = 0x21705084

    /** Headlight stalk / switch enum (0=off, 1=近光, 2=示廓灯, 3≈auto). */
    const val HEAD_LIGHT_SWITCH_STATE = 0x21405174

    /** Switch positions that mean real headlights may be on (近光 or 自动大灯). */
    const val SWITCH_LOW_BEAM = 1
    const val SWITCH_AUTO = 3

    private val LOW_BEAM_AREAS = intArrayOf(0, 1, 2)
    private val SWITCH_AREAS = intArrayOf(0)
    private val SUBSCRIBED_PROPERTIES = intArrayOf(LOW_BEAM_LIGHTS, HEAD_LIGHT_SWITCH_STATE)

    private const val PREF_FILE = "starlight_headlights"
    private const val PREF = "on"
    private const val CAR = "android.car.Car"
    private const val PROPERTY_SERVICE = "property"
    private const val PROPERTY_MANAGER = "android.car.hardware.property.CarPropertyManager"
    private const val PROPERTY_VALUE = "android.car.hardware.CarPropertyValue"
    private const val PROPERTY_LISTENER =
        "android.car.hardware.property.CarPropertyManager\u0024CarPropertyEventListener"

    private val listeners = CopyOnWriteArrayList<(Boolean) -> Unit>()
    private val main by lazy { Handler(Looper.getMainLooper()) }
    private val areaOn = HashMap<Int, Boolean>()

    @Volatile
    private var switchState: Int? = null

    private var appContext: Context? = null
    private var receiver: BroadcastReceiver? = null
    private var car: Any? = null
    private var propertyManager: Any? = null
    private var propertyListener: Any? = null
    private var connecting = false

    fun current(context: Context): Boolean? {
        synchronized(areaOn) {
            if (areaOn.isNotEmpty() || switchState != null) {
                return themeNight(areaOn.values.any { it }, switchState)
            }
        }
        val prefs = context.applicationContext.getSharedPreferences(PREF_FILE, Context.MODE_PRIVATE)
        if (!prefs.contains(PREF)) return null
        return prefs.getBoolean(PREF, false)
    }

    fun ensure(context: Context) {
        val app = context.applicationContext
        appContext = app
        StarlightDefaults.ensure(app)
        ensureBroadcasts(app)
        ensureCarProperty(app)
    }

    fun source(context: Context): CarPlayNightModeController.HeadlightSource =
        object : CarPlayNightModeController.HeadlightSource {
            private var remove: (() -> Unit)? = null
            override fun current(): Boolean? = current(context)
            override fun start(onNight: (Boolean) -> Unit): Boolean {
                ensure(context)
                remove?.invoke()
                remove = listen(onNight)
                current(context)?.let(onNight)
                return true
            }
            override fun stop() {
                remove?.invoke()
                remove = null
            }
        }

    fun listen(onNight: (Boolean) -> Unit): () -> Unit {
        listeners.add(onNight)
        return { listeners.remove(onNight) }
    }

    /** Works after WRITE_SECURE_SETTINGS / MODIFY_DAY_NIGHT_MODE is granted. */
    fun followSystemTheme(context: Context, night: Boolean) {
        val manager = context.getSystemService(UiModeManager::class.java) ?: return
        val mode = if (night) UiModeManager.MODE_NIGHT_YES else UiModeManager.MODE_NIGHT_NO
        if (manager.nightMode == mode) return
        runCatching { manager.setNightMode(mode) }
            .onFailure { error -> Log.w(TAG, "system theme not changed", error) }
    }

    /** Light bytes / scalars: night when the first byte / value is non-zero. */
    internal fun nightFromPropertyValue(value: Any?): Boolean? = when (value) {
        null -> null
        is Boolean -> value
        is Number -> value.toInt() != 0
        is ByteArray -> value.firstOrNull()?.toInt()?.and(0xff)?.let { it != 0 }
        is Array<*> -> value.firstOrNull()?.let { nightFromPropertyValue(it) }
        else -> null
    }

    /**
     * Theme night only for real headlights.
     * - switch unknown (`null`): trust low-beam (broadcast-only / first samples).
     * - switch 1 (近光) or 3 (自动): follow low-beam.
     * - switch 0 (off) or 2 (示廓灯): day — ignores flash-to-pass low-beam pulses.
     */
    internal fun themeNight(lowBeamOn: Boolean, switchState: Int?): Boolean = when (switchState) {
        null -> lowBeamOn
        SWITCH_LOW_BEAM, SWITCH_AUTO -> lowBeamOn
        else -> false
    }

    internal fun switchStateFromPropertyValue(value: Any?): Int? = when (value) {
        null -> null
        is Number -> value.toInt()
        is Boolean -> if (value) 1 else 0
        is ByteArray -> value.firstOrNull()?.toInt()?.and(0xff)
        is Array<*> -> value.firstOrNull()?.let { switchStateFromPropertyValue(it) }
        else -> null
    }

    private fun ensureBroadcasts(app: Context) {
        if (receiver != null) return
        val registered = object : BroadcastReceiver() {
            override fun onReceive(receiverContext: Context, intent: Intent) {
                // Ignore SIDELIGHT_* — that is 示廓灯, not 大灯.
                val lampOn = when (intent.action) {
                    ACTION_ON -> true
                    ACTION_OFF -> false
                    else -> return
                }
                val night = themeNight(lampOn, switchState)
                if (lampOn && !night) {
                    Log.d(TAG, "ignored broadcast ${intent.action} while switch=$switchState")
                    return
                }
                publish(app, night, "broadcast ${intent.action} switch=$switchState")
            }
        }
        val filter = IntentFilter().apply {
            addAction(ACTION_ON)
            addAction(ACTION_OFF)
            addAction(ACTION_SIDE_ON)
            addAction(ACTION_SIDE_OFF)
        }
        app.registerReceiver(registered, filter)
        receiver = registered
    }

    private fun ensureCarProperty(app: Context) {
        if (propertyManager != null || connecting) return
        if (runCatching { Class.forName(CAR) }.isFailure) {
            Log.i(TAG, "android.car missing")
            return
        }
        connecting = true
        val connection = object : ServiceConnection {
            override fun onServiceConnected(name: ComponentName?, service: IBinder?) {
                main.post { onCarConnected(app) }
            }
            override fun onServiceDisconnected(name: ComponentName?) {
                main.post {
                    Log.w(TAG, "car service disconnected")
                    propertyManager = null
                    propertyListener = null
                    car = null
                    connecting = false
                    // Retry shortly: car_service can restart.
                    main.postDelayed({ ensureCarProperty(app) }, 3_000L)
                }
            }
        }
        runCatching {
            val carCls = Class.forName(CAR)
            val created = carCls.getMethod(
                "createCar",
                Context::class.java,
                ServiceConnection::class.java,
                Handler::class.java,
            ).invoke(null, app, connection, main)
            car = created
            Log.i(TAG, "car createCar -> $created")
            if (created == null) {
                connecting = false
                Log.w(TAG, "createCar returned null")
                return
            }
            // Older android.car (Starlight) only binds after an explicit connect().
            runCatching { carCls.getMethod("connect").invoke(created) }
                .onSuccess { Log.i(TAG, "car connect() called") }
                .onFailure { error -> Log.w(TAG, "car connect() missing/failed", error) }
            if (carCls.getMethod("isConnected").invoke(created) == true) {
                onCarConnected(app)
            }
        }.onFailure { error ->
            connecting = false
            Log.w(TAG, "car unavailable", error)
        }
    }

    private fun onCarConnected(app: Context) {
        val carInstance = car ?: return
        if (propertyManager != null) {
            connecting = false
            return
        }
        runCatching {
            val carCls = Class.forName(CAR)
            val serviceName = runCatching {
                carCls.getField("PROPERTY_SERVICE").get(null) as String
            }.getOrDefault(PROPERTY_SERVICE)
            val manager = carCls.getMethod("getCarManager", String::class.java)
                .invoke(carInstance, serviceName)
                ?: error("null property manager")
            propertyManager = manager
            subscribe(app, manager)
            readInitial(app, manager)
            connecting = false
            Log.i(TAG, "low-beam + switch subscribed")
        }.onFailure { error ->
            connecting = false
            propertyManager = null
            Log.w(TAG, "property manager failed (need privileged CAR_EXTERIOR_LIGHTS?)", error)
        }
    }

    private fun subscribe(app: Context, manager: Any) {
        val listenerCls = Class.forName(PROPERTY_LISTENER)
        val listener = Proxy.newProxyInstance(
            listenerCls.classLoader,
            arrayOf(listenerCls),
        ) { _, method, args ->
            when (method.name) {
                "onChangeEvent" -> {
                    val value = args?.getOrNull(0)
                    main.post { onPropertyEvent(app, value) }
                }
                "onErrorEvent" -> {
                    Log.w(TAG, "property error prop=${args?.getOrNull(0)} area=${args?.getOrNull(1)}")
                }
            }
            defaultProxyResult(method.returnType)
        }
        propertyListener = listener
        val managerCls = Class.forName(PROPERTY_MANAGER)
        // Starlight ships an older android.car that still names this registerListener.
        val register = runCatching {
            managerCls.getMethod(
                "registerListener",
                listenerCls,
                Int::class.javaPrimitiveType,
                Float::class.javaPrimitiveType,
            )
        }.recoverCatching {
            managerCls.getMethod(
                "registerCallback",
                listenerCls,
                Int::class.javaPrimitiveType,
                Float::class.javaPrimitiveType,
            )
        }.getOrThrow()
        for (propId in SUBSCRIBED_PROPERTIES) {
            val registered = register.invoke(manager, listener, propId, 0f) as Boolean
            if (!registered) error("${register.name} 0x${Integer.toHexString(propId)} returned false")
        }
    }

    private fun readInitial(app: Context, manager: Any) {
        val mgrCls = Class.forName(PROPERTY_MANAGER)
        val getProperty = mgrCls.getMethod(
            "getProperty",
            Class::class.java,
            Int::class.javaPrimitiveType,
            Int::class.javaPrimitiveType,
        )
        readPropertyAreas(
            app,
            getProperty,
            manager,
            HEAD_LIGHT_SWITCH_STATE,
            SWITCH_AREAS,
            arrayOf(Integer::class.java, java.lang.Byte::class.java, ByteArray::class.java),
            "initial switch",
        )
        readPropertyAreas(
            app,
            getProperty,
            manager,
            LOW_BEAM_LIGHTS,
            LOW_BEAM_AREAS,
            arrayOf(
                ByteArray::class.java,
                Integer::class.java,
                java.lang.Boolean::class.java,
                java.lang.Byte::class.java,
            ),
            "initial low-beam",
        )
    }

    private fun readPropertyAreas(
        app: Context,
        getProperty: java.lang.reflect.Method,
        manager: Any,
        propId: Int,
        areas: IntArray,
        types: Array<Class<*>>,
        label: String,
    ) {
        for (area in areas) {
            var read = false
            for (type in types) {
                read = runCatching {
                    val property = getProperty.invoke(manager, type, propId, area)
                    onPropertyEvent(app, property)
                    true
                }.getOrDefault(false)
                if (read) break
            }
            if (!read) {
                Log.d(TAG, "$label area=$area empty")
            }
        }
    }

    private fun onPropertyEvent(app: Context, property: Any?) {
        if (property == null) return
        val valueCls = Class.forName(PROPERTY_VALUE)
        if (!valueCls.isInstance(property)) return
        val propId = valueCls.getMethod("getPropertyId").invoke(property) as Int
        val areaId = valueCls.getMethod("getAreaId").invoke(property) as Int
        val raw = valueCls.getMethod("getValue").invoke(property)
        when (propId) {
            HEAD_LIGHT_SWITCH_STATE -> {
                val next = switchStateFromPropertyValue(raw) ?: return
                switchState = next
                Log.d(TAG, "head-switch area=$areaId raw=$next")
                publishComputed(app, "switch=$next")
            }
            LOW_BEAM_LIGHTS -> {
                val on = nightFromPropertyValue(raw) ?: return
                synchronized(areaOn) {
                    areaOn[areaId] = on
                }
                publishComputed(app, "low-beam area=$areaId raw=${describe(raw)}")
            }
            else -> return
        }
    }

    private fun publishComputed(app: Context, reason: String) {
        val lowOn = synchronized(areaOn) { areaOn.values.any { it } }
        val switch = switchState
        val night = themeNight(lowOn, switch)
        if (lowOn && !night) {
            Log.d(TAG, "ignored low-beam while switch=$switch ($reason)")
        }
        publish(app, night, "$reason switch=$switch lowOn=$lowOn")
    }

    private fun publish(app: Context, night: Boolean, reason: String) {
        val prefs = app.getSharedPreferences(PREF_FILE, Context.MODE_PRIVATE)
        val previous = if (prefs.contains(PREF)) prefs.getBoolean(PREF, false) else null
        if (previous == night) {
            Log.d(TAG, "unchanged night=$night ($reason)")
            return
        }
        prefs.edit().putBoolean(PREF, night).apply()
        Log.i(TAG, "headlamps ${if (night) "on" else "off"} ($reason)")
        if (AirPlayPersistence.loadCarPlayNightMode(app) == CarPlayNightMode.HEADLIGHTS) {
            followSystemTheme(app, night)
            // Keep LingPlay chrome in sync when CarPlay host is not running.
            AppAppearanceRuntime.publishHost(this, night)
        }
        listeners.forEach { listener -> listener(night) }
    }

    private fun describe(value: Any?): String = when (value) {
        null -> "null"
        is ByteArray -> value.joinToString(prefix = "bytes[", postfix = "]") { (it.toInt() and 0xff).toString() }
        else -> value.toString()
    }

    private fun defaultProxyResult(type: Class<*>): Any? = when (type) {
        java.lang.Void.TYPE -> null
        java.lang.Boolean.TYPE -> false
        java.lang.Integer.TYPE -> 0
        java.lang.Long.TYPE -> 0L
        java.lang.Float.TYPE -> 0f
        java.lang.Double.TYPE -> 0.0
        else -> null
    }
}
