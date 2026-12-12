# PC 3.0 和 3.5 的本地高清贴图指南

[首页](../README.md) · [English](local-textures.en.md) · [工具源码](../tools/local_textures.py) · [原创材质英文提示词](texture-prompts.en.md)

## 可复制的总提示词

**[打开英文提示词 AI-TEXTURES.txt](../AI-TEXTURES.txt)**，全文复制给能操作本机文件、调用本地模型的 AI，同时让它打开解压后的工具目录。无需替换任何路径。只有聊天或绘图能力的 AI 无法直接扫描、保存本机文件。

AI 会先用玩家的语言询问游戏数据放在哪里。告诉它允许扫描的文件夹，并说明要存到安卓启动器正在用的游戏目录，还是先存到电脑上的游戏副本。它应等你回答后再开始。

### 选完目录之后

| 遇到的情况 | AI 应当怎么做 |
| --- | --- |
| 选中游戏目录或上级文件夹 | 只读扫描。结果中的 `.` 就是所选目录本身。 |
| 找到多份游戏、版本信息冲突或没扫完 | 展示候选位置和版本，请玩家选定或缩小范围。 |
| 选到 ZIP、光盘镜像或安装包 | 提示选择已解压的游戏目录。扫描工具不会解包。 |
| 选中 `texpack-local` 本身 | 先取得扫描上级游戏目录的授权，避免再套一层同名目录。 |
| 电脑上的 AI 无法访问手机 | 请玩家提供可访问的手机目录，或同意先存到电脑游戏副本。两种结果分开报告。 |
| 存在同编号文件、空间不足或无法写入 | 先报告冲突或权限问题，保留已有文件。 |

成品只放在**所选游戏根目录下的 `texpack-local/`**，与 `GameData/`、`FEData/` 同级。Android b19 以启动页 **游戏数据管理 → 可选本地贴图目录** 显示的位置为准。Windows 原版不读取此外置目录。旧 `texpack/` 和游戏原始文件全部保留。

## 先找对目录

游戏根目录指与 `Porsche.exe`、`install.txt`、`GameData/`、`FEData/` 同一层的目录。ZIP 内若有一层 `NFS5/`，解压后选这一层。两份 PC 样本的相对路径相同。

| 想改什么 | 相对游戏根目录的路径示例 | 选图时注意 |
| --- | --- | --- |
| 比赛路面、护栏、沿途建筑 | `GameData/Track/alps.fsh`、`GameData/Track/coastal.fsh` | 对照实际跑的赛道。两份样本在本层均有 15 个 FSH。 |
| 天空和远景 | `GameData/Track/Sky/Coastal.fsh` | 单独核对天空层。 |
| 车辆、车内饰件 | `GameData/CarModel/356aD.fsh`、`356aL.fsh`、`356a.tpg` | 检查车型和视角。TPG 不直接作为图像输入。 |
| 仪表和 HUD | `GameData/DashHud/speedKN.fsh` | 细小数字和透明刻度优先保留。 |
| 公共特效 | `GameData/Render/common.fsh`、`particle.fsh` | 首轮跳过烟尘和光效。 |
| 菜单、赛道预览 | `FEData/Art/BackButton.fsh`、`FEData/TrackArt/coastal.fsh` | 后者是菜单预览。比赛路面请查 GameData。 |

`version.txt` 仅供参考。工具只读比对两个已知 `Porsche.exe` 样本的完整 SHA-256，未收录的区版或改版会显示 `unknown`。它不会认证整个安装包。3.0 样本有 84 个车辆 FSH 和 40 个 TPG，带附加车的 3.5 样本有 92 和 44。车辆数量不能判定版本。若目录中还有 `.fsh.orig` 或 `.fsh.enhanced`，保留这些备份，按当前生效的 `.fsh` 核对。3.5 这个版本号本身不保证赛道已经增强。

**还需要什么原图？** FSH 是资源容器。车辆等素材可能在运行时拼成一张纹理页，游戏会按整页的像素找增强图。使用作者提供的匹配原页，或经授权的制作工具导出的、未经缩放的完整图页。可把获准使用的现成图页另放在独立的本地工作目录。工具不从 FSH、TPG 或程序中提取图片。仅凭目录和文字无法还原旧包的 1,652 张贴图。

## 本地 AI 的工具说明

在可信的工具项目里，用 Python 3.10 以上的版本加 `-B` 运行 `tools/local_textures.py`。路径由 AI 根据玩家选择和扫描结果确定，每个路径作为一个完整参数传入。避免使用链接、盘符根目录、网络共享和 `..`。图片处理另需 Pillow 10 以上。

1. **扫描。** 单独使用 `--scan` 加玩家指定的目录。只读检查本层和下方最多 3 层，最多检查 1,000 个目录和 20,000 个条目。即使退出码为 0，也应解析 JSON 的 `candidates`、`truncated`、`errors` 和 `archives`。`path` 和 `target` 都相对于同一个扫描起点，各自独立解析，不能再次拼接。`present` 仅说明文件夹存在。
2. **核对。** 单独使用 `--game` 加已选定的游戏根目录，核对程序指纹、版本标签与文件分布。只读检查程序文件。
3. **准备小样。** `--game` 指向已确认的根目录，`--pages` 指向只放获准原页的文件夹，`--source` 指向游戏目录和输入目录之外、尚未创建的新目录。支持边长 64、128、256 的方形 8 位 RGB/RGBA PNG，或 54 字节文件头、未压缩且有有效透明度的 32 位 BGRA BMP。工具会整理透明区域并去重。
4. **生成细节图。** 启用已批准的本地模型，将同名放大图写入另一个空目录。使用 [Real-ESRGAN NCNN Vulkan](https://github.com/xinntao/Real-ESRGAN-ncnn-vulkan#-usages) 时，`-i` 指向整理后的原页，`-o` 指向放大图目录，`-m` 指向已安装的模型目录，参数使用 `-n realesrgan-x4plus -s 4 -f png`。该模型接收图像。下面的英文提示词可交给支持参考图的模型，也可以用作质量检查标准。

```text
Upscale this authorized texture page to four times its width and height. Return one flat PNG.
Keep every region at its original relative coordinates. Preserve orientation, margins, colors, brightness and transparency. Do not add text, logos, shadows, reflections or objects.
Roads and walls — refine existing grain. Keep markings and wear aligned. Wrap only individual repeating tiles.
Body and interior — preserve panel edges, stitching and metal grain. Prevent color bleed between regions.
Foliage and fences — preserve fine stems, rods and holes. Avoid dark or white fringes.
Sky — retain clouds, gradients and the horizon. Avoid halos and added noise.
Instruments and menus — leave digits, arrows, lettering and tick marks unchanged. Skip uncertain pages.
```

5. **保存。** `--game` 指向选定的可写游戏根目录，`--source` 指向整理后的原页，`--detail` 指向同名放大图。省略 `--output`，工具自动计算唯一目标目录。两个目录第一层的 PNG 文件名须一一对应。已有同编号、同原始尺寸的页，输入有误，或合计超过 2,048 页时，工具会停止。后续批次应提前排除已经核对过的页。

| 原页 | 允许输入的放大图 | 最终 RGB PNG |
| --- | --- | --- |
| 64 × 64 | 256 × 256 | 256 × 256 |
| 128 × 128 | 256 或 512 方形 | 256 × 256 |
| 256 × 256 | 512 或 1024 方形 | 512 × 512 |

名称形如 `ai_1234abcd_64_256x256.png`。编号取原页逐行 RGB 数据与宽度低字节拼接后的 SHA-256 十六进制字符串第 9 到 16 位，透明度低于 128 的像素按黑色算。游戏仍使用原页的透明度。小块拼成的整页不能整体做平铺测试。

## 放到哪里，怎么确认

Windows 原版不会读取此目录。电脑上完成的是 Android b19 的待部署文件。手机打开 **游戏数据管理 → 可选本地贴图目录**，按显示的完整路径放置，相对所选游戏目录的示例为 `texpack-local/ai_1234abcd_64_256x256.png`。不要多嵌一层文件夹。旧 `texpack/` 保持原样，b19 不会自动迁移。此仓库不附带 APK。

1. 核对电脑和设备上的文件名、字节数及 SHA-256。文件一致说明传输完成。
2. 完全退出并重开游戏。高清和极致可加载本地页，经典档关闭该功能。使用相同视角观察细节、接缝和闪烁。检查原本可平铺的材质时先单独看 3 × 3 拼接。
3. 若能读取测试日志 `hle.log`，出现对应 PNG 文件名只说明建立了索引。`matches an entry` 应指向该文件并包含 `its own page`，再按同一纹理对象找 `drawn from the pack`。`layout only` 只说明布局近似，需另行复核。若 `texdump.txt` 或 `env.txt` 中的 `NFS5_TEXPACK` 覆盖项影响加载，只提示玩家检查，不回显或修改配置。缺少日志或没进目标场景时标为未验证。数据检查显示的原版和增强版赛道数量只统计 FSH。
4. 撤回时关闭游戏，只将本次清单中哈希仍一致的新增文件移至游戏目录外的备份。重新启动确认。无需回写任何 FSH。
