# NFS5 Android Launcher · 启动接口 / Launch interfaces

[中文使用指南](../README.md) · [English user guide](../README.en.md) · [项目简介 / Overview](about.md)

## Android

启动器通过[系统文件选择器](https://developer.android.com/training/data-storage/shared/documents-files)临时读取用户选中的目录。启动器不保留目录授权。以下两条路径都需要用户确认，目标不可用时会提示错误，不会自动启动另一份游戏。

The launcher uses the [system folder picker](https://developer.android.com/training/data-storage/shared/documents-files) for temporary access. It does not persist the grant. Both launch paths require confirmation. Failure to reach a target shows an error without trying a different app.

### GameNative v1.4.2

下表记录了已核对的接口。ARM64 掌机上安装 GameNative 时受到系统拦截。请先确认运行程序可以独立启动这份游戏。[测试范围](verification.md)

The table describes the integration we checked against upstream code. System protection blocked GameNative installation on our ARM64 handheld. First confirm that the runtime can launch your copy on its own. [Test results](verification.md)

适用于已在 [GameNative 标准版](https://github.com/utkarshdalal/GameNative/releases/tag/v1.4.2)中配置的自定义游戏。用该副本的 `.gamenative` 文件核对编号。若程序已把文件移到其私有目录且没有可靠编号，请直接从 GameNative 游戏库启动。

Configure a custom game in the [standard GameNative app](https://github.com/utkarshdalal/GameNative/releases/tag/v1.4.2) first. Check the ID against the configured copy’s `.gamenative` file. If the app moved that file to private storage and you cannot confirm the ID, open the game from its library.

| 字段 / Field | 值 / Value |
| --- | --- |
| 目标组件 / Component | `app.gamenative/app.gamenative.MainActivity` |
| 动作 / Action | `app.gamenative.LAUNCH_GAME` |
| `app_id` | 正整数 / Positive integer, 1–2147483647 |
| `game_source` | `CUSTOM_GAME` |

启动器识别两种格式，即单独的十进制正整数，或含顶层数字字段 `appId` 的 JSON 对象。最多接受 16 KiB，额外读取一个字节检测超长输入。不会按文件夹名称推算编号。确认后只发送编号和类别，不附带游戏路径、额外执行参数或目录权限。记住编号不会复制存档。

The metadata file can contain a positive decimal integer or a JSON object with a numeric top-level `appId`. The reader accepts up to 16 KiB and checks one more byte for overflow. The launcher never derives an ID from a folder name. It sends only the ID and category, without a game path, execution arguments or folder grant. Remembering an ID does not copy saves.

上游实现 / Upstream references · [快捷方式 / Shortcut](https://github.com/utkarshdalal/GameNative/blob/v1.4.2/app/src/main/java/app/gamenative/utils/ShortcutUtils.kt) · [请求解析 / Parsing](https://github.com/utkarshdalal/GameNative/blob/v1.4.2/app/src/main/java/app/gamenative/utils/IntentLaunchManager.kt) · [自定义游戏 / Custom games](https://github.com/utkarshdalal/GameNative/blob/v1.4.2/app/src/main/java/app/gamenative/utils/CustomGameScanner.kt) · [元数据 / Metadata](https://github.com/utkarshdalal/GameNative/blob/v1.4.2/app/src/main/java/app/gamenative/utils/GameMetadataManager.kt)

### OPEN_GAME v1

这是本项目定义的可选接口。它不属于 GameNative，也不适用于任意 Android 程序。接收程序开发者可在专用且对外开放的 Activity 中声明下面的过滤器。该入口需要自行验证请求。

This project defines this optional interface for other receivers. It is independent of GameNative. To participate, declare the following filter inside a dedicated exported activity and validate incoming requests in that activity.

```xml
<intent-filter>
    <action android:name="org.nfs5tools.action.OPEN_GAME" />
    <category android:name="android.intent.category.DEFAULT" />
</intent-filter>
```

| 参数 / Extra | 类型 / Type | 含义 / Meaning |
| --- | --- | --- |
| `protocol` | `int` | 当前版本 / Current version `1` |
| `tree_uri` | `String` | 用户选择的目录 URI，可能含文件夹名 / Selected tree URI, which may reveal folder names |

用户选定组件并确认后，启动器发出显式 Intent。目录标识只作为字符串传递，不附带读写权限、`ClipData` 或文件。接收程序应检查协议版本和目录标识，与自己获准访问的目录核对。若缺少授权，请让用户在接收程序中重新选择。目录不匹配时应停止，避免误开默认副本或写入其他存档。

After the user selects and confirms a component, the launcher sends an explicit intent. The tree URI travels as a string. No access grant, `ClipData` or file accompanies it. Verify the protocol and match the reference against an independently authorized selection. Ask the user to select the folder in the receiver if access is missing. Reject a mismatch to avoid starting another installation or writing to the wrong saves.

## 桌面端 · Desktop

| 方式 / Mode | 可执行程序 / Program | 数据位置 / Data location |
| --- | --- | --- |
| Windows 原版 / Original | `Porsche.exe` | 所选游戏目录就是工作目录 / The selected game folder is the working directory |
| OpenUnleashed | Windows `OpenUnleashed.exe` · Linux / macOS `OpenUnleashed` | 通过子进程环境变量 `NFS5_GAME_PATH` 指定 / Passed through the child’s `NFS5_GAME_PATH` |

`tools/launch_game.py` 默认只做预览。只有 `--launch` 会创建进程。原版路径会清除子进程继承的 `NFS5_GAME_PATH`。引擎路径要求可执行文件的绝对路径，并以该文件的父目录为工作目录。脚本不修改父进程的环境，也不代替游戏的安装或介质检查。

`tools/launch_game.py` previews by default. Only `--launch` creates a process. The original game’s child environment excludes any inherited `NFS5_GAME_PATH`. The independent engine requires an absolute executable path and runs in the executable’s directory. The parent environment stays unchanged. Installation and original media requirements still apply.

[引擎数据目录 / Engine data](https://github.com/Second-Boot/Open-Unleashed/blob/v0.3.0/docs/en/game-data.md) · [平台说明 / Platform guide](https://github.com/Second-Boot/Open-Unleashed/blob/v0.3.0/docs/en/install.md) · [测试 / Verification](verification.md)

This project is not endorsed by or affiliated with EA or its licensors.
