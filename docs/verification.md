# NFS5 Android Launcher · 下载校验与实测 / Verification

[中文首页](../README.md) · [English overview](../README.en.md) · [Android build](../android/BUILD.md)

## 核对下载文件 · Verify downloads

在[预览版发布页](https://github.com/fjqzzs/NFS5-Android-Launcher/releases/tag/v1.1.0-b2)下载所需文件和 `SHA256SUMS.txt`。用下列任一命令检查 APK。校验不符时请勿安装。Windows 请在下载目录运行 PowerShell，macOS 请用 `shasum -a 256` 替换 `sha256sum`。

Download the files you need and `SHA256SUMS.txt` from the [preview release](https://github.com/fjqzzs/NFS5-Android-Launcher/releases/tag/v1.1.0-b2). In the download directory, run the appropriate command below. On macOS, use `shasum -a 256` in place of `sha256sum`. Stop if the digest differs from the published value.

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath .\NFS5-Launcher-v1.1.0-b2.apk
```

```sh
sha256sum NFS5-Launcher-v1.1.0-b2.apk
```

| 1.1.0 b2 | SHA-256 |
| --- | --- |
| 签名包文件 / Signed APK | `29b7a073af6e3e7b4047f0e83894720c3fb33c66df5694ab6abb7383aab06731` |
| 签名证书 / Signing certificate | `52b8680841389a6a8766cdb010db70c8c9173f815ccd84840dd1d06eb93fdad3` |

安装 Android SDK Build-Tools 后，也可用下列命令核对签名及证书指纹。自己构建并签名的版本使用自己的证书，文件摘要也会不同。

With Android SDK Build-Tools on your path, verify the APK signature and compare the signer certificate fingerprint. A self-signed build uses your certificate and has a different file digest.

```sh
apksigner verify --verbose --print-certs NFS5-Launcher-v1.1.0-b2.apk
```

## ARM64 真机与模拟器 · Device results

**测试对象**　从 GitHub 下载的 1.1.0 b2 签名 APK。真机测试使用自有 PC 3.0 的独立副本，含完整四段生涯影片，初始存档目录为空。测试没有替换原有安装和存档。

**Test setup**　The hardware test used the signed 1.1.0 b2 APK from GitHub and an isolated copy of PC 3.0 with all four Evolution movies and an empty save folder. Existing installations and saves stayed separate.

| 环境 / Environment | 已验证 / Observed | 尚未验证 / Open questions |
| --- | --- | --- |
| AYANEO · Android 11 · ARM64 | 启动器安装成功，选择目录并识别 PC 3.0。<br>The launcher installed, read the folder and identified PC 3.0. | 主菜单、比赛、操控、声音和帧率。<br>Menu, races, controls, audio and frame rate. |
| Android 14 · x86_64 模拟器 / Emulator | 独立测试程序进入主菜单并播放回放。<br>A separate test receiver reached the menu and played a replay. | 该程序未分发。这次测试无法验证 GameNative 或真机比赛。<br>The receiver is private. This run did not test GameNative or racing on hardware. |
| 电脑工具 / Desktop tools | 用测试程序核对参数、工作目录和环境变量。<br>Test fixtures verified arguments, working directory and environment. | Windows 原版和 OpenUnleashed 的实际比赛。<br>Racing with the Windows original or OpenUnleashed. |

**掌机文件结果 / Handheld file report**

| 基础项 / Basics | 赛道 / Tracks | 生涯影片 / Movies | 文本表 / Tables | 字体 / Fonts | 布局 / Layouts |
| --- | --- | --- | --- | --- | --- |
| 4/4 | 15/15 | 4/4 | 3/3 | 15/15 | 9/9 |

这台掌机上，Google Play 保护机制阻止了 **GameNative 标准版 v1.4.2** 的安装。设备上也没有支持 `OPEN_GAME` 的应用。测试止于选择运行程序，未进入游戏。请保留系统保护。`3.5` 是检查器能比对的另一个样本，本次真机使用的是 `3.0`。

On this handheld, Google Play Protect blocked installation of **GameNative standard v1.4.2**. No installed app handled `OPEN_GAME`. The test stopped before the game could run. Keep system protections enabled. The inspector also recognizes a known `3.5` sample. This hardware test used `3.0`.

模拟器测试中，工作副本有一个存档和一个回放发生变化，来源目录中已核对的文件保持不变。请备份后使用独立副本。反馈时请分别说明能否打开运行程序、看到菜单、进入赛道并控制车辆。

On the emulator, one save and one replay changed in the working copy. The source files we checked stayed intact. Make a backup and use a separate copy. When reporting results, distinguish opening the runtime, reaching the menu, loading a track and controlling the car.

## 自动构建 · Continuous integration

[GitHub Actions](https://github.com/fjqzzs/NFS5-Android-Launcher/actions/workflows/checks.yml) 在全新检出目录里运行 Python 测试、Java 目录检查测试，并构建未签名的 APK。测试采用模拟目录，不读取玩家文件。签名和真机兼容性验证另行进行。

[GitHub Actions](https://github.com/fjqzzs/NFS5-Android-Launcher/actions/workflows/checks.yml) runs Python tests, exercises the Java inspector on synthetic input and builds an unsigned APK from a clean checkout. Signing and testing on physical devices are separate steps.

## Python

在仓库根目录执行下列命令。第一条检查标准库路径，第二条在安装 Pillow 10 以上时会运行图像测试。CI 另行安装固定版本的 Pillow 并检查导入，避免图像测试全部静默跳过。测试数据均在临时目录中创建。Windows 可用 `python`。

Run both commands from the repository root. The first run omits site packages. The second includes image tests when Pillow 10 or newer is installed. CI explicitly imports Pillow for that run. A native symlink check can skip if the operating system disallows creating links.

```sh
python3 -B -S -m unittest discover -s tests -v
python3 -B -m unittest discover -s tests -v
```

- `check_game.py` checks file layout. Its exit status is 0 for all four basics, 1 for a folder error and 2 for invalid arguments. Optional movies and language resources are reported separately.
- `local_textures.py --scan` returns candidate roots. Tests cover spaces, Unicode, multiple copies, archives, limits, denied access and target selection. Image tests cover alpha thresholds, two BMP row orders, invalid pairs, duplicate identities and rollback on a failed write.
- 目录检查的退出码 0 表示四个基础项通过。贴图扫描即使成功也可能没有候选项，需检查 JSON 报告。贴图工具的扫描与安装分开，只有选定根目录并提供匹配图页才会安装。

[English AI prompt](../AI-TEXTURES.txt) · [中文说明](local-textures.zh-CN.md) · [English guide](local-textures.en.md)

## Android

核心测试只需 JDK 17 或 21，无需 SDK、设备或游戏。以下命令在仓库外的临时目录编译合成测试。构建启动器另见[说明](../android/BUILD.md)。

The Java checks use synthetic nodes and a bounded input stream. Run with JDK 17 or 21. They require no SDK, Android device or game files.

```sh
classes="$(mktemp -d)"
javac --release 8 -encoding UTF-8 -d "$classes" android/src/org/nfs5tools/datacheck/Inspector.java android/tests/InspectorTest.java
java -cp "$classes" org.nfs5tools.datacheck.InspectorTest
```

Test the [launch integrations](launch.md) with a disposable copy. First confirm missing files prevent folder-based actions. A valid GameNative fixture should prefill its numeric ID. Try a blank ID, overflow, no receiving app, a cancelled handoff and two different folders. Confirm the receiver gets only its documented extras. Check the actual foreground screen before reporting a game launch. Keep the original saves separate from any writable copy.

桌面自动测试使用模拟进程，检查参数、工作目录、环境变量、路径拒绝和不带启动选项时的行为。实际游戏兼容性需在独立副本上单独测试。安卓验收请区分读到编号、交给接收程序、进入游戏和实际比赛。

For an on-device check, select a disposable local fixture. Compare checksums before and after, rotate the screen and try cancelling the picker. Verify that a text label alone never determines the executable version. Confirm the manifest requests no permissions. Keep test inputs, reports, device paths, keys and APKs outside the repository.

在设备上可选择临时样本，对比检查前后文件摘要，测试旋转屏幕与取消选择。检查器只将程序与两个已知样本对比。其余项目按文件存在和非空统计，不能验证玩法、游戏数据来源或贴图是否实际绘制。
