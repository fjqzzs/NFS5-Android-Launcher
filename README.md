# ![Game Folder Launcher · 游戏目录启动器](docs/launcher.svg)

<div align="center">

**《极品飞车5：保时捷之旅》**<br>
非官方启动器 · [下载 1.1.0 b2 预览版](https://github.com/fjqzzs/NFS5-Game-Folder-Launcher/releases/tag/v1.1.0-b2)

**简体中文** · [English](README.en.md)<br>
[Android](#go-android) · [电脑端](#go-desktop) · [检查结果](#go-report) · [常见问题](#go-faq)

</div>

检查 PC 游戏文件和四段生涯影片，再用本机程序启动游戏。单独检查文件无需安装引擎。

> [!IMPORTANT]
> **请自备游戏。** 在 Android 上玩还需另装能运行本作的程序。启动器只读取文件，运行游戏时可能改写存档和回放。**请先备份，再用副本操作。**

## 快速开始

解压后，选择直接包含以下四项的目录。

```text
游戏目录/
├── Porsche.exe
├── install.txt
├── FEData/
└── GameData/
```

<a name="go-android"></a>

## Android

**Android 8.0 及以上**　·　简体中文 / English　·　[从源码构建 APK](android/BUILD.md)

1. 从[发布页](https://github.com/fjqzzs/NFS5-Game-Folder-Launcher/releases/tag/v1.1.0-b2)下载 `NFS5-Launcher-v1.1.0-b2.apk`，按[校验说明](docs/verification.md)核对后安装。若只有源码 ZIP，请按上方说明构建并签名。
2. 点 **选择游戏目录**，在系统文件选择器中确认游戏副本。基础项不足 `4/4` 时，点 **重新选择目录**。
3. 查看[检查结果](#go-report)。要玩游戏，按已安装的运行程序选择下方入口。

### 用 GameNative 启动

在 [GameNative 标准版](https://github.com/utkarshdalal/GameNative/releases/tag/v1.4.2) 中添加自定义游戏，选定副本的 `Porsche.exe`。先确认它能在 GameNative 中独立运行。若导入时文件被移动，请在启动器里重新选择导入后的副本。

点 **用 GameNative 启动**，核对本机游戏编号，点 **启动**。启动器只发送编号和游戏类别。GameNative 按自己的游戏库记录打开游戏。

<details>
<summary><strong>找不到游戏编号、打开了另一份游戏，或想记住编号？</strong></summary>

- 从当前副本的 `.gamenative` 文件核对 `appId`。启动器会尝试预填，也可以手填已确认的编号。请勿填入 Steam 编号或游戏版本号。
- 复制或重新导入游戏后，编号可能改变。选目录不会改变 GameNative 的游戏库设置。无法确认编号时，请直接从 GameNative 的游戏库启动。
- 勾选 **在这台设备上记住编号**，下次打开启动器即可在首页确认启动。需要换副本时，在首页点 **清除已记住的编号**。

</details>

<details>
<summary><strong>使用其他兼容程序</strong></summary>

点 **其他兼容程序**，选择可信的接收程序并确认发送目录位置。只有支持 [OPEN_GAME v1](docs/launch.md) 的程序才会出现。接收程序需要自行取得文件访问权。启动前请在接收程序中确认所选副本。

</details>

> [!NOTE]
> 我们已核对 GameNative v1.4.2 的接口，尚未在 ARM 真机上用它验证本作。模拟器中的主菜单和回放测试使用了独立测试接收程序。

<a name="go-desktop"></a>

## 电脑端

**Python 3.10 及以上**　·　Windows / Linux / macOS

从[发布页](https://github.com/fjqzzs/NFS5-Game-Folder-Launcher/releases/tag/v1.1.0-b2)下载并解压源码，在包含 `tools/` 的目录打开终端。用自己的本地路径替换引号内的文字，保留引号。请避开链接、网络共享和 `..`。macOS 和 Linux 上可用 `python3`。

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

<a name="go-report"></a>

## 检查结果

| 项目 | 怎么看 |
| --- | --- |
| 基础项 `4/4` | 两个文件和两个目录均非空。缺项时先检查是否多选了一级父目录。 |
| 生涯影片 `0/4` | 在 `FEData/Movies/` 查找 `er1pc-av.mad` 到 `er4pc-av.mad`。影片缺失不影响基础项通过。 |
| 语言资源 | 核对 3 个文本表、15 份字体和 9 份布局。不同语言需要的文件不同。 |
| PC 版本 · Android | 将 `Porsche.exe` 的 SHA-256 与已记录的 3.0、3.5 样本比对，另读 `version.txt`。未识别或标签冲突时请核对来源。 |
| 赛道与贴图 · Android | 检查 15 个主赛道文件，统计 `texpack-local/` 中的非空 PNG。数量无法说明渲染效果。 |

电脑端 `check_game.py` 检查前三项。退出码 `0` 表示基础项通过，`1` 表示目录有问题，`2` 表示用法错误。工具不会下载缺失文件。

<a name="go-faq"></a>

## 常见问题

<details>
<summary><strong>为什么不把游戏引擎一起放进 APK？</strong></summary>

早期 Android 移植实验采用静态重编译。删掉车辆、影片和贴图后，原生库里依然包含从 PC 游戏转换的程序逻辑。我们没有获得分发这些代码和素材的许可。公开版改为通过系统接口调用玩家已有的程序。仓库和 APK 均不含原游戏或引擎。

[项目简介与技术路线](docs/about.md) · [EA 内容政策](https://help.ea.com/en/articles/security-and-rules/ea-content-policy/) · [发布范围](NOTICE.md)

</details>

<details>
<summary><strong>游戏内有汉化、高清贴图和帧率优化吗？</strong></summary>

中英文切换只涉及启动器界面。游戏内的语言、画质、手柄映射和帧率由实际运行程序决定。启动器不附带汉化、贴图包或性能补丁。

可选的[本地贴图工具](docs/local-textures.zh-CN.md)需要有权处理的原始图页、本地模型，以及支持相应格式的加载器。[英文 AI 提示词](AI-TEXTURES.txt)会先询问游戏位置。Windows 原版不读取这个外置贴图目录。

</details>

<details>
<summary><strong>哪些功能实际跑过？会修改我的存档吗？</strong></summary>

Android 14 x86_64 模拟器通过独立测试接收程序进入主菜单并播放了回放。该程序没有随包分发。测试中工作副本的一个存档和一个回放文件发生变化，来源目录里核对过的文件保持不变。

启动器只临时读取所选目录，不申请联网或全盘访问权限，不读取存档内容。Windows 的调用参数和工作目录用测试程序验证过，未用桌面原版或 OpenUnleashed 实际跑比赛。

</details>

---

[技术路线](docs/about.md) · [启动接口](docs/launch.md) · [测试](docs/verification.md) · [反馈指南](CONTRIBUTING.md) · [报告问题](https://github.com/fjqzzs/NFS5-Game-Folder-Launcher/issues/new/choose) · [安全反馈](SECURITY.md) · [发布范围](NOTICE.md)

反馈时请隐去个人路径和游戏编号，勿附游戏文件、存档、回放或密钥。

本项目与 EA、保时捷及相关权利方无隶属关系，未获其背书。

This project is not endorsed by or affiliated with EA or its licensors.
