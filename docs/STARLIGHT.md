# 五菱星光（本 fork）

这台车是上汽通用五菱星光，车机为 Ling OS，型号 `spm8666p2_64_car`，Android 9，固件 `V4.1.36`。无线 ADB 只使用 **5557**。本机构建的 DiPlay 连接 `127.0.0.1:5557`，不再连接 5555。电脑访问车机时用过的地址是 `172.20.10.3:5557`，该地址不写进应用。

工程模式是 `com.desaysv.sgmwengmode`。不要禁用工程模式、联发科工程模式、车辆设置、安卓设置、桌面、空调、倒车影像，以及蓝牙协议。

调试版版本名后缀是 `-starlight`。

## 代码改动

- `LocalAdb` 默认端口改为 5557，不再尝试 5555。
- 各语言里原来写着 `adb tcpip 5555` 的提示改成 5557。
- 调试版 `versionNameSuffix` 为 `-starlight`。
- 连接设置里有「打开工程模式」，打开 `com.desaysv.sgmwengmode.MainActivity`。无线 ADB 仍要在那个界面里手动打开。

## 车机实测配置（已生效）

### 1. 有线稳定：USB 充电电流改为低（500 mA）

默认高电流下，连接 CarPlay 出画面约 10 秒后车机 `xhci-mtk` 会报传输错误并断开 iPhone。在 `xcertplay_airplay.xml` 中将 `usb_charging_current` 设为 `low`（500 mA）后连接稳定不断线。

### 2. 重启免 ADB 授权：`usb_device_manager.xml`

星光删掉了系统的 `UsbPermissionActivity`，重启后无线 ADB 5557 也会关闭。通过 root ADB 调用车机自身的 `IUsbManager.setDevicePackage(device, "com.shihab.diplay.hudtest", 0)`，系统会在 `/data/system/users/0/usb_device_manager.xml` 写入永久绑定（注意：iPhone 上报的 USB 序列号为 40 字节，尾部含 16 个 `\0`，由系统序列化为 `&#0;`）。重启后无需打开无线 ADB，拔插 iPhone 即可自动授权并进入 CarPlay。

如需增加其他 iPhone，插上新手机后临时打开一次无线 ADB，再次调用 `setDevicePackage` 追加即可。

### 3. 车机声道映射（媒体 / 导航 / 通话）

实测这台星光车机的系统音频流编号如下：

| 音频用途 | 车机流编号 | 系统名称 | 输出设备 | DiPlay 设置 |
| --- | --- | --- | --- | --- |
| 通话 | `0` | `STREAM_VOICE_CALL` | 通话声道 | `call_media_output=false`（默认走 `USAGE_VOICE_COMMUNICATION`） |
| 音乐 / 媒体 | `3` | `STREAM_MUSIC` | `Speaker`（主输出） | `media_audio_channel=3` |
| 导航播报 | `11` | `STREAM_NAVIGATION` | `Speaker 2`（`navi_tts_out` 独立导航输出） | `navigation_audio_channel=11` |

（备选导航流：`16` 为 `STREAM_EXT_NAVIGATION`，同样走 `navi_tts_out`。）

### 4. 方控适配（347 电话/语音键）

实测这台星光方向盘传到安卓层的按键：音量 `24/25`、切歌 `87/88`、电话/语音键 `347`（`KEYCODE_VOICE_CONTROL`，不被系统拦截）。已在 `StarlightWheelKey` 中适配 `347`（不触发 Siri）：

- 无通话时短按：CarPlay **播放 / 暂停**
- 来电响铃时短按：**接听电话**
- 通话中 / 拨号中短按：**挂断电话**

## 已设置的开机 ADB

2026-12-04 在车机上写入，当时没有重启验证。这台车只有 USB ADB 和网络 ADB 两种。`svmtknetlogadb` 不是第三种 ADB，它只在开机后给联发科日志发广播，没有打开。

| 项 | 值 | 作用 |
| --- | --- | --- |
| `persist.sys.usb.config` | `adb` | USB 数据线 ADB，当时 `sys.usb.state` 也是 `adb` |
| `persist.sv.adb_debug` | `1` | 车机 OTG 调试开关，打开后 USB 口才进入 ADB |
| `persist.adb.tcp.port` | `5557` | `adbd` 会读这个持久端口，开机后监听 5557 |
| `settings global adb_enabled` | `1` | 开发者选项里的 USB 调试总开关 |
| `sys.wifiadb.enable` | `true` | 工程模式里的无线 ADB。它不是持久属性，重启后不一定还在 |
| `persist.sys.wifiadb.enable` | `true` | 只是把上面那个开关的意图记下来。启动脚本读的是 `sys.wifiadb.enable`，不读这一条 |

工程模式若在开机时把 `sys.wifiadb.enable` 写成 `false`，系统会把端口改成 0 并重启 `adbd`，从而盖掉 5557。2026-12-04 重启后，`5555` 和 `5557` 都没有自己打开。后来连上，是因为手动打开了工程模式里的 ADB 开关，不是开机设置生效。

## 已禁用

用 `pm disable-user --user 0` 禁用，没有卸载。`com.android.nfc` 是出厂就禁用的，不是这次关的。

| 程序 | 中文 |
| --- | --- |
| `com.arcvideo.car.iqy.video` | 爱奇艺 |
| `com.tencent.qqmusiccar` | QQ 音乐 |
| `com.karaoke.assistant` | K 歌助手 |
| `com.sgmw.lingos.sgmwmediamusic` | 车机音乐 |
| `com.desaysv.sgmwmediavideo` | 车机视频 |
| `com.sgmw.lingos.sgmwradio` | 收音机 |
| `com.android.car.media` | 车机媒体中心 |
| `com.android.car.media.localmediaplayer` | 本地播放器 |
| `com.desaysv.psmap` | 车机导航地图 |
| `com.android.car.mapsplaceholder` | 地图占位 |
| `com.baidu.map.location` | 百度定位服务 |
| `com.desaysv.e230.sgmwweather` | 天气 |
| `com.sgmw.themestore` | 主题商店 |
| `com.desaysv.usercenter` | 个人中心 |
| `com.yy.sgmwsmartreminder` | 智能提醒 |
| `com.desay_svautomotive.voice_engine` | 车机语音 |
| `com.android.car.messenger` | 短信 |
| `com.sgmw.lingos.btcall` | 蓝牙电话 |
| `com.example` | 电话拨号 |
| `com.android.nfc` | NFC（出厂已禁用） |

电话走 DiPlay 的 CarPlay，不走车机蓝牙电话。车机语音和主题商店是系统里实际获准使用麦克风的程序，二者都已禁用。

## 通话仍保留

| 程序 | 中文 | 原因 |
| --- | --- | --- |
| `com.android.bluetooth` | 蓝牙协议 | 无线 CarPlay 靠它发现 iPhone |
| `com.nforetek.bt` | 德赛蓝牙 | 车机实际使用的蓝牙 |
| `com.android.server.telecom` | 通话管理 | 系统通话底层，不是电话界面 |

蓝牙名称是 `F510C-484220`。

## 不要禁用

| 程序 | 中文 |
| --- | --- |
| `com.desaysv.sgmwengmode` | 五菱工程模式，无线 ADB 的入口 |
| `com.mediatek.engineermode` | 联发科工程模式 |
| `com.sgmw.lingos.setting` | 车辆设置 |
| `com.android.settings` | 安卓系统设置 |
| `com.sgmw.lingos.eq100.launcher` | 灵犀桌面 |
| `com.sgmw.lingos.hvac` | 五菱空调 |
| `com.android.car.hvac` | 空调底层界面 |
| `com.desaysv.inneravmservice` | 内置全景和倒车影像 |
| `com.android.bluetooth` | 蓝牙协议 |
| `com.nforetek.bt` | 德赛蓝牙 |
