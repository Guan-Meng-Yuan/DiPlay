# 五菱星光（本 fork）

这台车是上汽通用五菱星光，车机为 Ling OS，型号 `spm8666p2_64_car`，Android 9，固件 `V4.1.36`。无线 ADB 只使用 **5557**。本机构建的 DiPlay 连接 `127.0.0.1:5557`，不再连接 5555。电脑访问车机时用过的地址是 `172.20.10.3:5557`，该地址不写进应用。

工程模式是 `com.desaysv.sgmwengmode`。不要禁用工程模式、联发科工程模式、车辆设置、安卓设置、桌面、空调、倒车影像，以及蓝牙协议。

调试版版本名后缀是 `-starlight`。

## 代码改动

- `LocalAdb` 默认端口改为 5557，不再尝试 5555。
- 各语言里原来写着 `adb tcpip 5555` 的提示改成 5557。
- 调试版 `versionNameSuffix` 为 `-starlight`。
- 连接设置里增加「开机打开 ADB（实验性）」。打开时，在已经允许 DiPlay 使用本机 ADB 的前提下，写入 USB 调试、OTG 调试开关和 5557 网络 ADB。关掉开关不会关闭已经打开的 ADB。车机开机后，若该开关开着，DiPlay 会再写一次。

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

工程模式若在开机时把 `sys.wifiadb.enable` 写成 `false`，系统会把端口改成 0 并重启 `adbd`，从而盖掉 5557。2026-12-04 重启后，`5557` 没有马上打开；大约一分多钟后连上了，当时 `service.adb.tcp.port=5557`、`persist.adb.tcp.port=5557`、`sys.wifiadb.enable=true`、`sys.usb.state=adb`、`adb_enabled=1`。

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
