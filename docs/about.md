# NFS5 Android Launcher · 项目介绍与技术路线

[中文使用指南](../README.md) · [English user guide](../README.en.md) · [接口文档 / Integration](launch.md)

## 项目简介

**《极品飞车5：保时捷之旅》Android 启动器**是非官方移植项目中可以公开提供的配套工具。你准备 PC 版游戏文件，启动器负责检查和发送启动请求，另行安装的运行程序负责执行游戏。仓库还提供可选的电脑工具。

[1.1.0 b2 真机记录](verification.md)涵盖了在 ARM64 掌机上安装启动器和检查 PC 3.0 副本的过程。外部运行程序未能安装，比赛尚未验证。

如果电脑上同时保留了两个版本，手机上又有一份副本，启动前常会遇到两个问题。选中的目录有没有缺文件？运行程序打开的会不会是另一份存档？本项目把目录检查和启动确认放在一起，让玩家先看清选了什么，再决定用哪个程序打开。

### 技术路线

早期的 Android 原生移植实验采用**静态重编译**。构建工具把 PC 程序中的游戏逻辑转换为可编译的代码，再与负责图形、声音和输入的兼容层链接成 Android 原生库。即使删去车辆、影片和贴图，这个库仍然包含从原程序转换而来的游戏逻辑。

公开版采用**独立启动器**。玩家准备自己的游戏和可运行它的程序，启动器通过操作系统调用那个程序。启动器和游戏在不同进程中运行，启动器不加载上述原生库。

| 步骤 | 启动器做什么 | 玩家需要确认什么 |
| --- | --- | --- |
| 选择 | 只检查指定的本地目录。Android 使用系统文件选择器。 | 选的是可供游戏读写的独立副本，原件和备份另存。 |
| 检查 | 统计关键文件。Android 另将程序的 SHA-256 与两个已记录的样本比对，单独显示版本标签。 | 版本和资源符合预期。文件计数无法证明所有内容完整。 |
| 启动 | Android 发送本地游戏编号或目录标识。电脑端按所选方式启动本地进程。 | GameNative 编号对应正确副本，或接收程序显示了正确的目录。 |
| 运行 | 启动请求发出后，游戏由外部程序运行。 | 画质、输入、语言、存档和回放行为取决于该程序。 |

举例来说，两个安装目录都可能包含 `Porsche.exe`。GameNative 根据自己的游戏库编号启动游戏。选中某个文件夹不会自动更改 GameNative 中已经配置的路径，所以复制或重新导入游戏后要重新核对编号。

### 为什么不随包提供游戏

玩家购买游戏后可以按适用许可使用自己的副本。要把原程序、转换后的游戏逻辑或第三方素材发布给其他人，项目还需要相应的分发权。我们没有取得这些许可。

[EA 内容政策](https://help.ea.com/en/articles/security-and-rules/ea-content-policy/)限制旧作复刻、粉丝游戏和游戏修改，并说明 EA 不代第三方授权音乐、品牌或配音等内容。该页面列出的修改指南没有涵盖本作。[GitHub 服务条款](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service)要求上传者确认自己有权发布相关内容。

因此，仓库和启动器 APK 都不包含原程序、游戏衍生运行库、从游戏提取的素材、高清贴图包、游戏内翻译包或玩家数据，也不提供镜像下载或绕过原版验证的功能。启动器可以帮助你找到缺失的文件，补齐文件仍需使用你有权使用的来源。详见[发布范围](../NOTICE.md)。

---

## Project overview

**NFS5 Android Launcher** is the public companion to an unofficial Android port of *Need for Speed: Porsche Unleashed* (*Porsche 2000*). It checks your PC installation and sends a launch request. A separately installed app runs the game. Optional desktop tools are included.

The [1.1.0 b2 hardware report](verification.md) covers installation and PC 3.0 file checks on an ARM64 handheld. Installation of the external app was blocked, so racing remains unverified.

When you have two installations on a PC and another copy on a handheld, two questions matter before you start. Does this copy have the files you need? Will the runtime open the copy with the saves you intended to use? The launcher puts the file report and the choice of launch target in one place.

### How it works

An earlier Android experiment used **static recompilation**. Build tools translated game logic from the PC executable into code that could be compiled and linked with an Android compatibility layer for graphics, audio and input. Removing cars, movies and textures still left translated game logic in that native library.

The public release is a **standalone launcher**. You supply the installation and a program capable of running it. The launcher uses the operating system to start that program in a separate process. It never loads the experimental library.

| Step | What the launcher does | What to verify |
| --- | --- | --- |
| Select | Inspects the local folder you choose. Android uses the system folder picker. | Use a working copy. Keep the original and your backup separate. |
| Inspect | Counts key files. On Android it also compares the executable’s SHA-256 with two recorded samples and displays the version label separately. | Check the version and counts. File counts alone cannot establish integrity. |
| Launch | Sends a game ID or folder reference on Android. On desktop it starts the local program you selected. | Match the GameNative ID to the correct copy or confirm the folder in the receiving app. |
| Play | The external program runs the game. | That program determines graphics, input, language support and how saves and replays are handled. |

For example, two installations can both contain `Porsche.exe`. GameNative starts a library entry by ID. Selecting a folder here does not change the path configured inside GameNative. Check the ID again after copying or reimporting a game.

### Why we leave the game out

We have no permission to redistribute the original game, its translated game logic or licensed third-party material. A player’s ownership of a copy does not grant this project distribution rights.

[EA’s content policy](https://help.ea.com/en/articles/security-and-rules/ea-content-policy/) restricts game revivals, fan games and modifications. EA also explains that it cannot grant permission for third-party content such as music, brands or voices. The mod guidelines listed there do not cover this title. [GitHub’s Terms of Service](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service) require uploaders to have the right to post what they share.

We exclude the original executable, game-derived runtime libraries, extracted assets, HD texture packs, in-game translations and player data from both the repository and the launcher APK. The tools do not supply disc images or bypass the game’s checks. If files are missing, restore them from a source you have permission to use. See the [distribution notice](../NOTICE.md).

This project is not endorsed by or affiliated with EA or its licensors.
