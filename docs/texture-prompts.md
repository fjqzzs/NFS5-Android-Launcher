# 原创材质英文提示词与中文使用说明

[首页](../README.md) · [English](texture-prompts.en.md) · [测试范围](verification.md)

如需 AI 主动询问位置、扫描游戏并保存匹配贴图，请直接复制[英文安装提示词](../AI-TEXTURES.txt)。本页的英文提示词用于单独创作材质和检查质量。

想先看效果，可以把第一条提示词复制到图像生成器，生成一张沥青材质。把同一张图排成三行三列，缩小看有没有重复的斑块，放大看接缝。

| 手上有什么 | 用哪一段 | 得到什么 |
| --- | --- | --- |
| 只有想法 | 第 1 节，给图像生成器 | 一张原创材质候选图 |
| 自己画的图或已获处理许可的图片 | 第 2 节，交给本地工具 | 可对照的放大副本 |
| 想批量检查 | 第 3 节，给编程 AI | 本地工具的代码和测试 |

整套实验可以只用文字和自制测试图。不要要求复刻现有游戏的贴图、车标、涂装或商标。请勿向 AI 服务、仓库或工单提交游戏文件、私人图片、存档、回放、路径、日志或密钥。以下内容不提供游戏资源，也不保证生成结果可以直接载入游戏。

## 1. 给图像生成器

每个代码块可以单独复制。前两种需要四边循环平铺。最后一种保留透明留白，单独检查轮廓。

### 干燥沥青，远看不抢眼

```text
Create an original square base color texture of dry, fine-grained asphalt. Target 1024 × 1024 pixels, covering about two meters on each side. Orthographic view from directly above. Fill the frame with slightly warm charcoal gray aggregate, subtle variations in stone size and a few smooth pale grains. Keep the contrast low and retain a fine grain at one quarter size. Tile seamlessly in both axes. Match the scale of the grain at the edges and center. Use even diffuse light. Omit directional shading, reflections, water, tire tracks, road markings, distinctive cracks, letters and symbols. Output a single flat texture.
```

### 拉丝金属，控制明暗带

```text
Create an original light gray brushed aluminum base color texture, viewed head on without perspective. Target 1024 × 1024 pixels. Fine horizontal strokes run across the surface with slight natural changes in width and brightness. Keep average brightness even. Tile on both axes with the same grain direction at the left and right edges. Show surface color alone. Omit baked highlights, shadows, reflections, panel joints, screws, borders, labels and lettering. Output a flat material sample with no finished object.
```

### 透明枝叶，检查叶缘

```text
Design one original cluster of broad leaves seen straight on in orthographic view. Target a transparent 1024 × 1024 RGBA PNG. Use about ten olive and sage leaves, connected fine stems and open gaps of different sizes between leaves. Keep silhouettes crisp with gently antialiased edges and at least 5 percent fully transparent padding on each side. Omit outlines, drop shadows, lettering and symbols. Keep the background genuinely transparent without painting a checkerboard. Show a single isolated cluster.
```

有些生成器会忽略尺寸、平铺要求或透明通道。先看实际文件信息。只有 RGB 时，不要把白底或棋盘格当作透明背景。

## 2. 用本地图片做超分对照

**Real-ESRGAN 接收图像，不接收文字提示词。** 上面的文字用于生成新图。超分会推测细节，无法证明推测出来的纹理就是原始细节。运行前核对输入授权和本地模型的适用范围。这里不附带程序或模型。

1. 取一张自己制作的 256 × 256 不透明材质副本。先用普通插值缩放到 1024 × 1024，另存为对照图。保留输入不动。
2. 若已装有支持下列参数的 Windows NCNN Vulkan 版本及对应模型，可在独立实验目录中运行这条示例。输入文件名为 `sample.png`，输出文件名需尚未使用。

   ```powershell
   .\realesrgan-ncnn-vulkan.exe -i sample.png -o sample-x4.png -n realesrgan-x4plus -s 4
   ```

3. 先核实输出确为 1024 × 1024，再并排看同尺寸的普通插值版和超分版。若出现规则方块、白边或虚构纹理，保留较自然的版本。平铺材质可先向四边循环扩展，再按放大倍数裁出中心区域，减少边界伪影。
4. **透明图另做处理。** 单独保留 Alpha。先把轮廓内的颜色向相邻全透明像素延伸，再处理 RGB，避免把黑底或白底带进边缘。柔和的透明度用线性插值，明确的二值遮罩用最近邻。按同一尺寸和偏移合回 Alpha，分别叠到黑白底上检查。不要把多块拼在一起的图集直接送去放大。

## 3. 给编程 AI 的完整任务

这是一份写工具的需求。复制文字即可，测试数据由代码生成。先审阅生成的代码，再在离线临时目录试跑。

```text
Write a Python 3.10+ command-line utility to inspect PNG materials that I own or have permission to process. Use the standard library and an existing local installation of Pillow. Supply complete code, a minimal usage example and unittest tests. Keep it offline. Never download dependencies or models, invoke external commands, read game directories, modify inputs or build game packages.

Support --input, --output, --kind tile|cutout and --scale 1|2|4. Default to a report only. Create a new output folder only with --write. Accept a single RGB or RGBA PNG. Reject links, existing output directories, overlapping input and output, multi-frame files, indexed images and excessive dimensions. Check the header and estimate memory before decoding or allocating large images. On failure, return a concise reason and nonzero exit status without printing full paths. Omit personal image metadata from outputs.

Produce a conventional resize for comparison and a JSON report with dimensions, mode, alpha range, fractions of fully and partly transparent pixels, and estimated RGBA8 bytes. Preserve aspect ratio. Use Lanczos for RGB. Premultiply soft alpha before resizing and convert back to straight alpha afterward. Provide an explicit nearest-neighbor option for binary masks. Preserve color space information and report unsupported profiles instead of proceeding.

For tile mode, wrap the padding and crop to the target size after scaling. Report mean absolute differences between adjacent pixels across left/right and top/bottom seams separately. Compare those values with internal adjacent pixel differences in the same channels and units. Do not require identical outermost pixels. Produce a 3 × 3 preview and a half-width and half-height cyclic shift preview with bounded memory use.

For cutouts, retain transparent padding and skip tiling. Preview on black and white, compare visible area fractions before and after scaling and stop if transparency disappears. Check each output’s dimensions and channels. Generate tests for a periodic gradient, a deliberate seam, a fully transparent image, a soft-edged circle and a binary mask. Test existing output paths, excessive dimensions, damaged files and unchanged input hashes. Distinguish manual review warnings from read or write failures. Make no claims of game compatibility.
```

## 4. 验收一张候选图

| 怎么看 | 重点看什么 |
| --- | --- |
| 三乘三平铺，循环平移半幅 | 接缝在中心是否突然变亮，是否出现反复可见的斑点或方块 |
| 黑白底切换，缩到一半和四分之一 | 枝叶边缘是否出现亮边、暗边、孔洞闭合或细枝消失 |
| 同一大小并排比较 | 在实际显示尺寸下，新增细节能否看见，是否出现摩尔纹 |
| 估算内存 | 未压缩 RGBA8 单层约为宽 × 高 × 4 字节。256² 约 0.25 MiB，1024² 约 4 MiB。两边各放大 4 倍，像素数变成 16 倍。缩小层级、预览和工作缓冲还要额外空间。 |

若没有明显改善，保留小图。适配自有渲染器时，还要单独核对纹理坐标、采样方式、色彩空间、缩小层级、图集留边及设备预算。通过图片检查只能说明图片本身符合本次实验的要求。
