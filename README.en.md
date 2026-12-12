# ![Game Folder Launcher](docs/launcher.svg)

<div align="center">

**Need for Speed: Porsche Unleashed**<br>
Unofficial launcher · [Get 1.1.0 b2](https://github.com/fjqzzs/NFS5-Game-Folder-Launcher/releases/tag/v1.1.0-b2)

[简体中文](README.md) · **English**<br>
[Android](#go-android) · [Desktop](#go-desktop) · [Check results](#go-report) · [FAQ](#go-faq)

</div>

Check your PC copy of *Porsche Unleashed* (also known as *Porsche 2000*) for missing files and all four Evolution movies. You can run the checks without an engine, then use a local app to play.

> [!IMPORTANT]
> **Bring your own game files.** On Android, you also need an app that runs the PC game. The launcher only reads files. Playing may change saves and replays. **Back them up and use a working copy.**

## Quick start

Extract the game and select the folder containing these four items.

```text
Game folder/
├── Porsche.exe
├── install.txt
├── FEData/
└── GameData/
```

<a name="go-android"></a>

## Android

**Android 8.0 or later**　·　English / 简体中文　·　[Build the APK](android/BUILD.md)

1. Download `NFS5-Launcher-v1.1.0-b2.apk` from the [preview release](https://github.com/fjqzzs/NFS5-Game-Folder-Launcher/releases/tag/v1.1.0-b2). [Verify the APK](docs/verification.md) before installing. If you only have the source ZIP, follow the build guide above to build and sign the APK.
2. Tap **Choose game folder** and confirm the working copy in the system picker. If the basic check falls short of `4/4`, tap **Choose another folder**.
3. Read the [check results](#go-report). To play, follow the instructions below for the app you use.

### Launch with GameNative

Add a custom game in the [standard GameNative app](https://github.com/utkarshdalal/GameNative/releases/tag/v1.4.2). Select `Porsche.exe` in your working copy and make sure GameNative can run it on its own. If the import moved the files, select the imported copy in the launcher.

Tap **Launch with GameNative**, verify the local game ID and tap **Launch**. The launcher sends only the ID and game type. GameNative opens the matching entry in its own library.

<details>
<summary><strong>Missing ID, wrong copy or want to save the ID?</strong></summary>

- Check `appId` in the current copy’s `.gamenative` file. The launcher tries to fill it in. You can also enter the verified number yourself. Do not use a Steam ID or game version.
- Copying or reimporting a game may change its ID. Selecting a folder does not update GameNative’s library. If you cannot verify the ID, launch directly from that library.
- Select **Remember this number on this device** to confirm it from the home screen next time. Tap **Forget saved ID** when switching copies.

</details>

<details>
<summary><strong>Use another compatible app</strong></summary>

Tap **Other compatible apps**, choose a trusted receiver and confirm sharing the folder location. Only apps that implement [OPEN_GAME v1](docs/launch.md) appear here. The receiver needs its own access to the folder. Check which copy it will use before you start.

</details>

> [!NOTE]
> We checked the GameNative v1.4.2 interface. Gameplay with GameNative on ARM hardware remains untested. The main menu and replay tests on the emulator used a separate test receiver.

<a name="go-desktop"></a>

## Desktop

**Python 3.10 or later**　·　Windows / Linux / macOS

Extract the [source ZIP](https://github.com/fjqzzs/NFS5-Game-Folder-Launcher/releases/tag/v1.1.0-b2) and open a terminal in the folder containing `tools/`. Replace the placeholders with local paths. Keep the quotes and avoid links, network shares and `..`. Use `python3` on macOS or Linux if needed.

**Check files only**　List missing, empty or unreadable items without running the game.

```sh
python -B tools/check_game.py "YOUR_GAME_FOLDER"
```

**Start the Windows original**　The first command previews the launch. Run the second after verifying the program and backing up your saves.

```sh
python -B tools/launch_game.py "YOUR_GAME_FOLDER"
python -B tools/launch_game.py "YOUR_GAME_FOLDER" --launch
```

<details>
<summary><strong>Use OpenUnleashed on Windows, Linux or macOS</strong></summary>

Install the engine separately. This option requires only the two nonempty folders `FEData/` and `GameData/`. The second path must point to the engine binary. Choose `OpenUnleashed.exe` on Windows or `OpenUnleashed` on Linux and macOS. On macOS, choose the executable inside the app bundle.

```sh
python -B tools/launch_game.py "YOUR_GAME_FOLDER" --engine "ABSOLUTE_PATH_TO_ENGINE_BINARY"
```

This command previews the launch. Append `--launch` when ready. Only the engine process receives `NFS5_GAME_PATH`. A process ID means the program started. The engine still needs to support your data. See the [engine’s data directory guide](https://github.com/Second-Boot/Open-Unleashed/blob/v0.3.0/docs/en/game-data.md).

</details>

<a name="go-report"></a>

## Check results

| Item | What it means |
| --- | --- |
| Basic items `4/4` | Both files and both folders are present and nonempty. If something is missing, check whether you selected the parent folder. |
| Evolution movies `0/4` | Look for `er1pc-av.mad` through `er4pc-av.mad` in `FEData/Movies/`. Missing movies do not fail the basic check. |
| Language files | The report covers three text tables, 15 fonts and nine layouts. Each language uses a different subset. |
| PC version · Android | The launcher compares the SHA-256 of `Porsche.exe` with known 3.0 and 3.5 samples and reads `version.txt` separately. Check your source if the fingerprint is unknown or the two disagree. |
| Tracks and textures · Android | It checks 15 track files and counts nonempty PNGs in `texpack-local/`. A count cannot tell you whether a texture renders correctly. |

The desktop `check_game.py` script covers the first three rows. Exit code `0` means the basic check passed, `1` indicates a folder problem and `2` indicates a usage error. The tools never download missing files.

<a name="go-faq"></a>

## FAQ

<details>
<summary><strong>Why does the APK ship without a game engine?</strong></summary>

An earlier Android experiment used static recompilation. Even after we removed the cars, movies and textures, the native library contained logic translated from the PC game. We do not have permission to redistribute that code or those assets. The public launcher uses the operating system to call an app you already have. The repository and APK contain neither the game nor an engine.

[How it works](docs/about.md) · [EA’s content policy](https://help.ea.com/en/articles/security-and-rules/ea-content-policy/) · [Distribution notice](NOTICE.md)

</details>

<details>
<summary><strong>Does it add translations, HD textures or frame rate improvements?</strong></summary>

The language switch changes the launcher interface. In-game languages, graphics, controller mappings and frame rates depend on the program running the game. The launcher includes no translations for the game, texture packs or performance patches.

The optional [local texture tools](docs/local-textures.en.md) require authorized source images, a local model and a compatible loader. The [English AI prompt](AI-TEXTURES.txt) asks for the game location first. The original Windows game does not read this external texture folder.

</details>

<details>
<summary><strong>What has been tested? Can my saves change?</strong></summary>

A separate test receiver reached the main menu and played a replay on an Android 14 x86_64 emulator. That receiver is not distributed. One save and one replay changed in the working copy. The files we checked in the source folder stayed intact.

The launcher uses temporary access to the selected folder. It requests no network or all-files permission and skips save contents. A test program verified Windows launch arguments and the working directory. Racing with the original desktop game or OpenUnleashed remains untested.

</details>

---

[How it works](docs/about.md) · [Launch interfaces](docs/launch.md) · [Tests](docs/verification.md) · [Contributing](CONTRIBUTING.md) · [Report an issue](https://github.com/fjqzzs/NFS5-Game-Folder-Launcher/issues/new/choose) · [Security](SECURITY.md) · [Distribution notice](NOTICE.md)

Omit personal paths and game IDs from reports. Do not upload game files, saves, replays or keys.

This project is not endorsed by or affiliated with EA or its licensors. It has no affiliation with Porsche AG.
