# NFS5 Android Launcher · 1.1.0 build 2

[English overview](../README.en.md) · [简体中文首页](../README.md)

The published 1.1.0 build 2 appears on Android as **Game Folder Launcher** or **游戏目录启动器**. Its package ID and on-device names remain unchanged.

This companion launcher for *Need for Speed: Porsche Unleashed* checks a selected game folder and sends a [user-confirmed request](../docs/launch.md) to a separate runtime. It contains no engine. The APK declares no permissions and packages only the compiled manifest, resources and a single DEX. Its application ID is `org.nfs5tools.datacheck`, with minimum API 26 and target API 35.

本程序检查游戏目录，并按用户确认的目标调用独立安装的兼容程序。APK 不含游戏引擎。应用不声明权限。APK 只含编译后的清单、资源和一个 DEX。

## Offline build · 离线构建

Have Python 3.10+, JDK 17 or 21, Android SDK Platform 35 and Build-Tools 35.0.0 installed locally. Set `JAVA_HOME` and either `ANDROID_SDK_ROOT` or `ANDROID_HOME`. The script also checks the usual SDK directories and looks for the JDK on PATH. It uses the Python standard library, AAPT2, javac, D8 and zipalign. It never downloads dependencies or accesses signing keys.

提前安装 Python 3.10 以上、JDK 17 或 21、Android SDK Platform 35 和 Build-Tools 35.0.0。建议设置 `JAVA_HOME` 和 `ANDROID_SDK_ROOT` 或 `ANDROID_HOME`。脚本也会检查常见 SDK 目录和 PATH 中的 JDK。构建不下载依赖，不读取密钥。

Run from the repository root. Use a **new directory outside the repository** with an existing, writable parent. Temporary files live under that parent. For a second build, choose another new directory.

在仓库根目录运行。指定仓库外尚未创建的新目录，父目录须已存在且可写。临时文件也放在该父目录下。复测时换一个新目录。

### PowerShell

```powershell
$out = Join-Path (Get-Item -LiteralPath .).Parent.FullName 'launcher-build-2'
python -B android/build.py --output "$out"
```

### macOS / Linux

```sh
out="$(dirname "$PWD")/launcher-build-2"
python3 -B android/build.py --output "$out"
```

On success, the script prints the SHA-256 of `NFS5-Launcher-v1.1.0-b2-unsigned.apk`. To check reproducibility, compare two unsigned builds using identical source files and tool versions. Only signed APKs are installable.

构建成功会打印未签名 APK 的 SHA-256。使用相同源码和工具版本重复构建，比较两个未签名文件的摘要。安装前需完成签名。

## Maintainer signing · 维护者本地签名

Use the Android SDK's `apksigner` on PATH and a private keystore outside the repository. The PowerShell example keeps the unsigned file and prompts for passwords interactively. Keep keys, passwords and local configuration out of the repository.

将 Build-Tools 中的 `apksigner` 加入 PATH，使用仓库外已有的签名密钥库。以下命令保留未签名包，密码由工具交互询问。密钥、密码和本机配置不得提交。

```powershell
$unsigned = Join-Path $out 'NFS5-Launcher-v1.1.0-b2-unsigned.apk'
$signed = Join-Path $out 'NFS5-Launcher-v1.1.0-b2.apk'
if (Test-Path -LiteralPath $signed) { throw 'Signed output already exists' }
$keystore = Read-Host 'Path to your private keystore'
$keyAlias = Read-Host 'Signing key alias'
apksigner sign --ks "$keystore" --ks-key-alias "$keyAlias" --out "$signed" "$unsigned"
if ($LASTEXITCODE -ne 0) { throw 'Signing failed' }
apksigner verify --verbose --print-certs "$signed"
if ($LASTEXITCODE -ne 0) { throw 'Signature verification failed' }
Get-FileHash -Algorithm SHA256 -LiteralPath $signed
```

Compare the reported certificate digest with the expected release identity. Keep the same signing identity for updates. Publish the hash of the signed file separately.

核对证书摘要是否符合预期。更新时沿用原签名身份，另行记录签名后 APK 的摘要。
