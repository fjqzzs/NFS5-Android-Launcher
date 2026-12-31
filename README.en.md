> [!NOTE]
> **Latest Release: `v1.3.5-b40` (Multilingual)** — Visit the [v1.3.5-b40 release page](https://github.com/fjqzzs/NFS5-Android-Launcher/releases/tag/v1.3.5-b40) to download dual-arch APKs (`arm64-v8a` / `x86_64`), optional `NFS5-HD-Texpack-Optional.zip`, `SHA256SUMS.txt`, and `INSTALL-GUIDE-zh-CN.txt` (Chinese guide: [安装指南.txt](安装指南.txt)).
> - `v1.3.5-b40`: Fixes Nitro true world linear velocity (`esi + 0x33C/0x344`, forward `0xD60`), brake byte `0xD80`, reverse check `v_fwd`, low-fuel (`<12%`) dim-amber ring, `EGLContext` guard, and 288 missing XML strings across 12 locales (0 missing across 15 locales). Verified on Redmi: 2.2 s boost `0 → 40 → 112 km/h`.
> - `v1.3.4-b39`: Fixes portrait orientation lock being overridden by SDL2.
> - `v1.3.3-b38` – `v1.3.0`: Redesigned 14-key 3-theme pad (F5 telemetry, F6 chase mirror, dual-mode Nitro), true widescreen & foldable hot-switch (default OFF → 4:3), anchored 2D HUD, cheat sandbox toggle, and `10:9` touch mapping fix.
> - `v1.2.6-b34` – `v1.2.2-b30`: Auto-seeds empty in-race BGM playlists in legacy saves, fixes `.mad` movie black screen/missing corners, adds 16-language support (retail 3.5 `84 cars` `festrings.loc`), and audits `/sdcard/NFS5` assets.
> - Notice: `v1.3.5-b40` APKs bundle statically recompiled `libporsche_hle.so` (signer `c743260d...147e9`), and the optional texpack is AI-upscaled from original textures (no EA base game files bundled). Below is the preserved `v1.1.0-b2` clean-room checker documentation and tools.

# ![Need for Speed: Porsche Unleashed · NFS5 Android Launcher](docs/launcher.svg)

<div align="center">

**Need for Speed: Porsche Unleashed**<br>
《极品飞车5：保时捷之旅》<br>
**Unofficial Android Launcher**<br>
[**Get APK**](https://github.com/fjqzzs/NFS5-Android-Launcher/releases/download/v1.1.0-b2/NFS5-Launcher-v1.1.0-b2.apk) · [1.1.0 b2 preview](https://github.com/fjqzzs/NFS5-Android-Launcher/releases/tag/v1.1.0-b2) · [Verify](docs/verification.md)

[简体中文](README.md) · **English**<br>
[Android](#go-android) · [Check results](#go-report) · [Desktop](#go-desktop) · [FAQ](#go-faq)

</div>

This companion launcher grew out of an unofficial Android port of *Need for Speed: Porsche Unleashed* (*Porsche 2000*). It recognizes known PC 3.0 and 3.5 executables, checks tracks, language files and all four Evolution movies, then sends a launch request to the app you choose.

> [!IMPORTANT]
> **To check files**, all you need is your own PC installation and this APK.<br>
> **To race on Android**, you also need a separate app that can run the game. The public APK contains no game files or native port engine.<br>
> [**Hardware test**](docs/verification.md)　An ARM64 handheld passed the file checks. Installation of the external app was blocked. We could not test the main menu or racing on that device.

<a name="go-android"></a>

## Get started on Android

Use Android 8.0 or later. Back up your saves and replays first. The launcher reads files. The app running the game can write to them, so use a working copy.

### 1. Prepare your game folder

Copy your PC installation to your phone or handheld. Extract any archive first. Find the folder where you can see all four items below. Keep the rest of the installation, too.

```text
Game folder/
├── Porsche.exe
├── install.txt
├── FEData/
└── GameData/
```

### 2. Install and check

1. Download [`NFS5-Launcher-v1.1.0-b2.apk`](https://github.com/fjqzzs/NFS5-Android-Launcher/releases/download/v1.1.0-b2/NFS5-Launcher-v1.1.0-b2.apk). [Verify the file](docs/verification.md) before installing it. Look for **Game Folder Launcher** or **游戏目录启动器** on your home screen, depending on the system language.
2. Tap **Choose game folder**. Open the working copy in the system picker, tap **Use this folder** and allow access. On some handhelds, use the D-pad to highlight the folder and press Enter to open it.
3. Review the [check results](#go-report). If the basic count falls short of `4/4`, tap **Choose another folder**. At `4/4`, two launch options appear. If you only wanted to check files, you’re done.

### 3. Choose how to launch

**Using GameNative**　Add a custom game in the [standard GameNative app](https://github.com/utkarshdalal/GameNative/releases/tag/v1.4.2). Select `Porsche.exe` in your working copy. Confirm that you can play it directly from that library first. If import moved the game, select the imported copy in the launcher.

Tap **Launch with GameNative**, verify the local game ID and tap **Launch**. GameNative opens the matching library entry. Check the ID again if you change folders.

**Using another app**　Tap **Other compatible apps**. Only apps that implement this project’s [OPEN_GAME interface](docs/launch.md) appear here. Confirm the receiving app and the copy it will open before sharing the folder location.

<details>
<summary><strong>Why am I asked for an ID even without GameNative?</strong></summary>

- Cancel if you haven’t imported the game. This version asks for the number before it checks whether GameNative can open. Never guess the ID or enter a Steam ID or PC version number.
- Check the suggested ID against `appId` in the imported copy’s `.gamenative` file. You can enter a verified ID manually. If the ID is unavailable, use GameNative’s library directly.
- Select **Remember this number on this device** to confirm the launch from the home screen next time. Tap **Forget saved ID** before switching copies. Only the number is saved.
- If Android blocks the external app, keep system protections enabled. File checks still work.

</details>

<details>
<summary><strong>Why is the list of compatible apps empty?</strong></summary>

`OPEN_GAME` is specific to this project. A Windows compatibility app may not implement it. A receiver also needs its own access to the folder.

If neither option works, you can still check files. Make sure the external app can run this copy on its own. If it does and a launch request fails, please [report the problem](CONTRIBUTING.md).

</details>

<a name="go-report"></a>

## Check results

`4/4` covers the four basic items. Tracks, movies and language files have separate counts. You still need to start the game to confirm that it runs.

| Item | What it means |
| --- | --- |
| Basic items `4/4` | Both files and both folders are present and nonempty. If something is missing, check whether you selected the parent folder. |
| Evolution movies | Look for `er1pc-av.mad` through `er4pc-av.mad` in `FEData/Movies/`. Restore missing movies from your own media. |
| Language files | The report covers three text tables, 15 fonts and nine layouts. Each language uses a different subset. |
| PC version · Android | The launcher compares the SHA-256 of `Porsche.exe` with known 3.0 and 3.5 samples and reads `version.txt` separately. Check your source if the fingerprint is unknown or the two disagree. |
| Tracks and textures · Android | It checks 15 track files and counts nonempty PNGs in `texpack-local/`. A count cannot tell you whether a texture renders correctly. |

The desktop `check_game.py` script covers the first three rows. Exit code `0` means the basic check passed, `1` indicates a folder problem and `2` indicates a usage error. The tools never download missing files.

<a name="go-desktop"></a>

## Optional desktop tools

**Python 3.10 or later**　·　Windows / Linux / macOS

Download and extract the [source ZIP](https://github.com/fjqzzs/NFS5-Android-Launcher/releases/download/v1.1.0-b2/NFS5-Launcher-v1.1.0-b2-Source.zip) and open a terminal in the folder containing `tools/`. Replace the placeholders with local paths. Keep the quotes and avoid links, network shares and `..`. Use `python3` on macOS or Linux if needed.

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

<a name="go-faq"></a>

## FAQ

<details>
<summary><strong>How is the launcher related to the Android port?</strong></summary>

An earlier Android experiment used static recompilation. Even after we removed the cars, movies and textures, the native library contained logic translated from the PC game. We do not have permission to redistribute that code or those assets. The public launcher uses the operating system to call an app you already have. The repository and APK contain neither the game nor an engine.

[How it works](docs/about.md) · [EA’s content policy](https://help.ea.com/en/articles/security-and-rules/ea-content-policy/) · [Distribution notice](NOTICE.md)

</details>

<details>
<summary><strong>Does it add translations, HD textures or frame rate improvements?</strong></summary>

The launcher follows the system language and provides English and Chinese labels. In-game languages, graphics, controller mappings and frame rates depend on the program running the game. The launcher includes no translations for the game, texture packs or performance patches.

The optional [local texture tools](docs/local-textures.en.md) require authorized source images, a local model and a compatible loader. The [English AI prompt](AI-TEXTURES.txt) asks for the game location first. The original Windows game does not read this external texture folder.

</details>

<details>
<summary><strong>Did the emulator and handheld run the same software?</strong></summary>

A separate test receiver reached the main menu and played a replay on an Android 14 x86_64 emulator. That receiver is not distributed. On an Android 11 ARM64 handheld, the public APK passed the file checks, but Google Play Protect blocked installation of GameNative v1.4.2. We could not start the game on that device.

On the emulator, one save and one replay changed in the working copy. The files we checked in the source folder stayed intact.

The launcher uses temporary access to the selected folder. It requests no network or all-files permission and skips save contents. A test program verified Windows launch arguments and the working directory. Racing with the original desktop game or OpenUnleashed remains untested.

</details>

---

[How it works](docs/about.md) · [Launch interfaces](docs/launch.md) · [Build the APK](android/BUILD.md) · [Test results](docs/verification.md) · [Contributing](CONTRIBUTING.md) · [Report an issue](https://github.com/fjqzzs/NFS5-Android-Launcher/issues/new/choose) · [Security](SECURITY.md) · [Distribution notice](NOTICE.md)

[Offline guide from the release](https://github.com/fjqzzs/NFS5-Android-Launcher/releases/download/v1.1.0-b2/NFS5-Launcher-v1.1.0-b2-Guide.html) · [SHA-256 checksums](https://github.com/fjqzzs/NFS5-Android-Launcher/releases/download/v1.1.0-b2/SHA256SUMS.txt). The guide uses the original name, Game Folder Launcher. See this page for the latest hardware results.

Omit personal paths and game IDs from reports. Do not upload game files, saves, replays or keys.

This project is not endorsed by or affiliated with EA or its licensors. It has no affiliation with Porsche AG.
