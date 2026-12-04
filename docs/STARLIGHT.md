# 五菱星光（本 fork）

这台车是上汽通用五菱星光，车机为 Ling OS，型号 `spm8666p2_64_car`，Android 9，固件 `V4.1.36`。无线 ADB 只使用 **5557**。本机构建的 DiPlay 连接 `127.0.0.1:5557`，不再连接 5555。电脑访问车机时用过的地址是 `172.20.10.3:5557`，该地址不写进应用。

工程模式是 `com.desaysv.sgmwengmode`。这台车只能从工程模式打开无线 ADB，重启后无线 ADB 会关闭。不要禁用工程模式、联发科工程模式、车辆设置、安卓设置、桌面、空调、倒车影像，以及蓝牙协议。

调试版版本名后缀是 `-starlight`。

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
