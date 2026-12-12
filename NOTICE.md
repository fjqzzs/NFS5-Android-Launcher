# 发布范围 · Distribution scope

[项目简介与技术路线 / Project overview](docs/about.md) · [中文使用指南](README.md) · [English user guide](README.en.md)

此仓库仅包含独立 Android 启动器的源码及构建脚本、电脑端目录检查和启动程序、本地贴图工具、测试、工作流和项目说明（含原创材质提示词）。文件夹图标和首页的山路插图为本工具原创。名称和文件名用于辨识兼容目标。涉及的游戏、品牌和商标归各自权利方所有。

- 仓库没有随附原版资源、从游戏程序生成的代码、游戏翻译包、安卓运行库或第三方编译产物。
- 启动器使用 Android 平台和 Java 标准 API，构建时需自备 SDK 和 JDK。电脑端启动和目录检查使用 Python 标准库。CI 按固定提交引用 [actions/checkout](https://github.com/actions/checkout)，不在此仓库复制该工具。
- 贴图指南仅提供文字。本地贴图的图像处理需要另行安装 [Pillow](https://github.com/python-pillow/Pillow)。提到的第三方工具和模型均需另行准备。请核对工具、模型、输入素材及输出用途各自的许可条件。
- 目前没有为这份源码授予独立的开源许可。公开可见不代表可以任意再分发。详见 [GitHub 对仓库许可的说明](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository)。
- [EA 内容政策](https://help.ea.com/en/articles/security-and-rules/ea-content-policy/)限制旧作复刻、粉丝游戏和修改。本工具只检查和请求启动玩家自行准备的本地程序，未获 EA 背书。用户提供数据并不自动取得制作、修改或分发其他内容的许可。请核对你的游戏版本、运行环境、素材和所在地适用的条款。工具不会下载游戏、绕过原版光盘检查或打包其他引擎。

The launcher invokes a separately supplied program. Users must check the terms applicable to their own copies, runtimes and materials. The [EA content policy](https://help.ea.com/en/articles/security-and-rules/ea-content-policy/) restricts revivals, fan games and modifications. No permission to redistribute a game, derived code, third-party works or modified assets is implied.

The repository contains source for the Android launcher and desktop utilities, tests, a CI workflow, documentation and text prompts. It excludes the original game, translated game logic, language packs, native runtime libraries and third-party binaries. Product names and filenames identify the software being studied. Trademarks and game content remain with their respective owners. No separate open-source license has been granted for this snapshot. See [GitHub’s licensing guide](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository).

The texture guide contains text only. Image processing requires a separate installation of Pillow. Check the terms for each tool, model, input and intended use of the output. No game images, model weights, native libraries or signing materials are included. The folder icon and the mountain road illustration were drawn for this tool. The Android build uses the locally installed platform SDK and JDK.

This project is not endorsed by or affiliated with EA or its licensors.
