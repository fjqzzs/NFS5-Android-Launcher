> [!NOTE]
> **最新版本：`v1.3.5-b40`（多国语言版）** — 前往 [v1.3.5-b40 Release 页面](https://github.com/fjqzzs/NFS5-Android-Launcher/releases/tag/v1.3.5-b40) 下载双架构 APK（`arm64-v8a` / `x86_64`）、可选高清贴图包 `NFS5-HD-Texpack-Optional.zip`、`SHA256SUMS.txt` 与 `INSTALL-GUIDE-zh-CN.txt`（详见仓库根目录 [安装指南.txt](安装指南.txt)）。
> - `v1.3.5-b40`：修复氮气加速真实线速度 `esi + 0x33C/0x344` 与车头速度 `0xD60`、刹车 `0xD80` / 倒车 `v_fwd` 判定、低燃料暗琥珀色环、`EGLContext` 重建保护，并补齐 12 种语言 XML 缺失词条 288 条（15 语言零缺失）。Redmi 真机实测 2.2s 直线加速 `0 → 40 → 112 km/h`。
> - `v1.3.4-b39`：修复「锁定竖屏」无效及被 SDL2 覆盖回横屏。
> - `v1.3.3-b38` ～ `v1.3.0`：全套重绘 14 键 3 主题虚拟按键（F5 车况 / F6 后视镜 / 双模式氮气）、原生真宽屏与折叠屏热切换（默认关闭锁定 4:3）、2D HUD 分区锚定不拉伸、金手指沙盒开关与 `10:9` 触控映射修复。
> - `v1.2.6-b34` ～ `v1.2.2-b30`：自动修复旧存档空比赛 BGM 播放列表、修复 `.mad` 过场动画黑屏与缺角、内置 16 种语言支持（兼容零售 3.5 `84 cars` `festrings.loc`）及 `/sdcard/NFS5` 完整版资源检测。
> - 提醒：`v1.3.5-b40` APK 含静态重编译原生库 `libporsche_hle.so`（签名 `c743260d...147e9`），高清贴图包源自原版超分，均不含 EA 原版游戏文件；下方保留 `v1.1.0-b2` 纯目录检查启动器说明与工具。

# ![《极品飞车5：保时捷之旅》Android 启动器 · NFS5 Android Launcher](docs/launcher.svg)

<div align="center">

**《极品飞车5：保时捷之旅》**<br>
Need for Speed: Porsche Unleashed<br>
**非官方 Android 启动器**<br>
[**下载 APK**](https://github.com/fjqzzs/NFS5-Android-Launcher/releases/download/v1.1.0-b2/NFS5-Launcher-v1.1.0-b2.apk) · [1.1.0 b2 预览版](https://github.com/fjqzzs/NFS5-Android-Launcher/releases/tag/v1.1.0-b2) · [校验文件](docs/verification.md)

**简体中文** · [English](README.en.md)<br>
[Android](#go-android) · [检查](#go-report) · [电脑](#go-desktop) · [问答](#go-faq)

</div>

本启动器来自《极品飞车5：保时捷之旅》（欧版名 *Porsche 2000*）的 Android 移植项目。用它识别 PC 版 3.0 和 3.5 的已知样本，检查赛道、语言文件和四段生涯影片，再选择程序启动游戏。

> [!IMPORTANT]
> **只检查文件**，准备好 PC 版游戏副本和本页的 APK 即可。<br>
> **想在 Android 上比赛**，还需要能运行本作的兼容程序。公开 APK 不含游戏和原生移植引擎。<br>
> [**真机进度**](docs/verification.md)　ARM64 掌机已通过目录检查。外部运行程序安装受阻，尚未验证主菜单和比赛。

<a name="go-android"></a>

## Android 快速上手

适用于 Android 8.0 及以上。先备份存档和回放，操作时使用独立副本。启动器只读检查，运行游戏的程序可能写入副本。

### 1. 准备游戏目录

将自己的 PC 版安装目录复制到设备上。请先解压，找到能同时看到以下四项的那一层。保留其余游戏文件。

```text
游戏目录/
├── Porsche.exe
├── install.txt
├── FEData/
└── GameData/
```

### 2. 安装并检查

1. 下载 [`NFS5-Launcher-v1.1.0-b2.apk`](https://github.com/fjqzzs/NFS5-Android-Launcher/releases/download/v1.1.0-b2/NFS5-Launcher-v1.1.0-b2.apk)，按[校验说明](docs/verification.md)核对后安装。桌面图标名称是 **游戏目录启动器** 或 **Game Folder Launcher**，随系统语言显示。
2. 点 **选择游戏目录**，打开副本所在的文件夹，在系统选择器中点“使用此文件夹”并允许访问。部分掌机可用方向键选中目录，再按回车进入。
3. 查看[检查结果](#go-report)。基础项不足 `4/4` 时，点 **重新选择目录**。达到 `4/4` 后会出现两个启动入口。只想找缺失文件的玩家到这里就可以了。

### 3. 选择启动方式

**已经在用 GameNative**　先在 [GameNative 标准版](https://github.com/utkarshdalal/GameNative/releases/tag/v1.4.2) 中添加自定义游戏，选择副本里的 `Porsche.exe`，确认从它的游戏库能直接运行。若导入时文件移动了，请重新选择导入后的目录。

回到启动器，点 **用 GameNative 启动**，核对本机游戏编号，点 **启动**。GameNative 按游戏库编号打开游戏。换目录后请再次核对编号。

**已经有其他兼容程序**　点 **其他兼容程序**。列表里只会出现支持本项目 [OPEN_GAME 接口](docs/launch.md) 的应用。确认接收程序和副本后再发送目录位置。

<details>
<summary><strong>没装 GameNative 也弹出编号框，应该填什么？</strong></summary>

- 没有已导入的游戏时请取消。此版本会先询问编号，点启动后才检查能否打开 GameNative。请勿猜编号、填 Steam 编号或填 PC 版本号。
- 导入后，用对应副本中 `.gamenative` 的 `appId` 核对预填值，也可手填已确认的编号。无法确认时直接从 GameNative 游戏库启动。
- 勾选 **在这台设备上记住编号** 后，下次可在首页确认启动。换副本前点 **清除已记住的编号**。记住的只有编号。
- 如果系统阻止安装运行程序，请保留系统保护。你仍可使用文件检查功能。

</details>

<details>
<summary><strong>为什么列表里没有能启动游戏的应用？</strong></summary>

`OPEN_GAME` 是本项目定义的可选接口。已安装的 Windows 兼容程序可能没有实现它。接收程序也需要自己取得目录访问权。

如果两个入口都不可用，当前设备只能完成文件检查。请先确认外部程序能独立运行这份游戏。若能独立运行却无法从启动器打开，请按[反馈指南](CONTRIBUTING.md)报告。

</details>

<a name="go-report"></a>

## 检查结果

`4/4` 只说明检查的四项齐全。赛道、影片和语言文件分别统计，游戏是否能启动还要实际运行验证。

| 项目 | 怎么看 |
| --- | --- |
| 基础项 `4/4` | 两个文件和两个目录均非空。缺项时先检查是否多选了一级父目录。 |
| 生涯影片 · Evolution | 在 `FEData/Movies/` 查找 `er1pc-av.mad` 到 `er4pc-av.mad`。缺片时请从自有介质补齐。 |
| 语言资源 | 核对 3 个文本表、15 份字体和 9 份布局。不同语言需要的文件不同。 |
| PC 版本 · Android | 将 `Porsche.exe` 的 SHA-256 与已记录的 3.0、3.5 样本比对，另读 `version.txt`。未识别或标签冲突时请核对来源。 |
| 赛道与贴图 · Android | 检查 15 个主赛道文件，统计 `texpack-local/` 中的非空 PNG。数量无法说明渲染效果。 |

电脑端 `check_game.py` 检查前三项。退出码 `0` 表示基础项通过，`1` 表示目录有问题，`2` 表示用法错误。工具不会下载缺失文件。

<a name="go-desktop"></a>

## 可选的电脑工具

**Python 3.10 及以上**　·　Windows / Linux / macOS

下载并解压[源码 ZIP](https://github.com/fjqzzs/NFS5-Android-Launcher/releases/download/v1.1.0-b2/NFS5-Launcher-v1.1.0-b2-Source.zip)，在包含 `tools/` 的目录打开终端。用自己的本地路径替换引号内的文字，保留引号。请避开链接、网络共享和 `..`。macOS 和 Linux 上可用 `python3`。

**只检查文件**　列出缺失、为空或无法读取的项目，不启动游戏。

```sh
python -B tools/check_game.py "游戏目录" --lang zh
```

**运行 Windows 原版**　第一行只预览。确认程序可信并已备份后，用第二行启动。

```sh
python -B tools/launch_game.py "游戏目录" --lang zh
python -B tools/launch_game.py "游戏目录" --lang zh --launch
```

<details>
<summary><strong>通过 OpenUnleashed 启动 · Windows、Linux、macOS</strong></summary>

请单独安装引擎。此方式只要求 `FEData/` 和 `GameData/` 两个非空目录。第二个路径必须指向引擎可执行文件。Windows 选择 `OpenUnleashed.exe`，Linux 和 macOS 选择 `OpenUnleashed`。macOS 请指向应用包内的可执行文件。

```sh
python -B tools/launch_game.py "游戏目录" --engine "引擎可执行文件的绝对路径" --lang zh
```

这条命令只预览，确认后在末尾加 `--launch`。仅引擎子进程会收到 `NFS5_GAME_PATH`。看到进程号表示程序已启动，游戏能否运行仍取决于引擎和数据。参见[数据目录说明](https://github.com/Second-Boot/Open-Unleashed/blob/v0.3.0/docs/en/game-data.md)。

</details>

<a name="go-faq"></a>

## 常见问题

<details>
<summary><strong>为什么叫移植项目的启动器？原生引擎在哪里？</strong></summary>

早期 Android 移植实验采用静态重编译。删掉车辆、影片和贴图后，原生库里依然包含从 PC 游戏转换的程序逻辑。我们没有获得分发这些代码和素材的许可。公开版改为通过系统接口调用玩家已有的程序。仓库和 APK 均不含原游戏或引擎。

[项目简介与技术路线](docs/about.md) · [EA 内容政策](https://help.ea.com/en/articles/security-and-rules/ea-content-policy/) · [发布范围](NOTICE.md)

</details>

<details>
<summary><strong>游戏内有汉化、高清贴图和帧率优化吗？</strong></summary>

启动器界面跟随系统语言，提供中文和英文。游戏内的语言、画质、手柄映射和帧率由实际运行程序决定。启动器不附带汉化、贴图包或性能补丁。

可选的[本地贴图工具](docs/local-textures.zh-CN.md)需要有权处理的原始图页、本地模型，以及支持相应格式的加载器。[英文 AI 提示词](AI-TEXTURES.txt)会先询问游戏位置。Windows 原版不读取这个外置贴图目录。

</details>

<details>
<summary><strong>模拟器能进入主菜单，真机也能玩吗？</strong></summary>

两次测试使用的运行程序不同。Android 14 x86_64 模拟器通过独立测试接收程序进入主菜单并播放了回放。该程序没有随包分发。Android 11 ARM64 掌机安装本页的 APK 并完成检查后，Google Play 保护机制拦截了 GameNative v1.4.2 的安装。这次未能进入游戏。模拟器测试中，工作副本的一个存档和一个回放文件发生变化，来源目录里核对过的文件保持不变。

启动器只临时读取所选目录，不申请联网或全盘访问权限，不读取存档内容。Windows 的调用参数和工作目录用测试程序验证过，未用桌面原版或 OpenUnleashed 实际跑比赛。

</details>

---

[技术路线](docs/about.md) · [启动接口](docs/launch.md) · [构建 APK](android/BUILD.md) · [实测与校验](docs/verification.md) · [反馈指南](CONTRIBUTING.md) · [报告问题](https://github.com/fjqzzs/NFS5-Android-Launcher/issues/new/choose) · [安全反馈](SECURITY.md) · [发布范围](NOTICE.md)

[下载发布时的离线手册](https://github.com/fjqzzs/NFS5-Android-Launcher/releases/download/v1.1.0-b2/NFS5-Launcher-v1.1.0-b2-Guide.html) · [SHA-256 清单](https://github.com/fjqzzs/NFS5-Android-Launcher/releases/download/v1.1.0-b2/SHA256SUMS.txt)。手册沿用原名 Game Folder Launcher，最新真机进度见本页。

反馈时请隐去个人路径和游戏编号，勿附游戏文件、存档、回放或密钥。

本项目与 EA、保时捷及相关权利方无隶属关系，未获其背书。

This project is not endorsed by or affiliated with EA or its licensors.
