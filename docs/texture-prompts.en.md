# AI prompts for original HD textures

[Home](../README.en.md) · [简体中文](texture-prompts.md) · [Verification](verification.md)

[Use the installation prompt](../AI-TEXTURES.txt) if you want the agent to ask where your game is stored, scan the folder and install matched pages. The prompts on this page create standalone materials for experiments.

To try one example, copy the asphalt prompt into an image generator. Arrange nine copies of the result in a three-by-three grid. Zoom out to spot repetition, then zoom in to check the seams.

| Starting point | Where to start | Result |
| --- | --- | --- |
| An idea | Section 1, image generator | An original material candidate |
| A picture you made or have permission to process | Section 2, local upscaler | A larger copy for comparison |
| Several candidates to review | Section 3, coding assistant | Local checker code and tests |

You can do this experiment with text and synthetic images alone. Avoid copying existing game art, badges, liveries or trademarks. Keep game files, personal images, saves, replays, paths, logs and credentials out of AI services, repositories and issue reports. These prompts supply no game assets and cannot guarantee that the results will load in a game.

## 1. Prompts for an image generator

Each prompt works on its own. The first two materials should repeat across both axes. The third is a single transparent cutout with room around its edges.

### Dry asphalt that reads well at a distance

```text
Create an original square base color texture of dry, fine-grained asphalt. Target 1024 × 1024 pixels, covering about two meters on each side. Orthographic view from directly above. Fill the frame with slightly warm charcoal gray aggregate, subtle variations in stone size and a few smooth pale grains. Keep the contrast low and retain a fine grain at one quarter size. Tile seamlessly in both axes. Match the scale of the grain at the edges and center. Use even diffuse light. Omit directional shading, reflections, water, tire tracks, road markings, distinctive cracks, letters and symbols. Output a single flat texture.
```

### Brushed metal without bands of light

```text
Create an original light gray brushed aluminum base color texture, viewed head on without perspective. Target 1024 × 1024 pixels. Fine horizontal strokes run across the surface with slight natural changes in width and brightness. Keep average brightness even. Tile on both axes with the same grain direction at the left and right edges. Show surface color alone. Omit baked highlights, shadows, reflections, panel joints, screws, borders, labels and lettering. Output a flat material sample with no finished object.
```

### A leafy branch with transparent edges

```text
Design one original cluster of broad leaves seen straight on in orthographic view. Target a transparent 1024 × 1024 RGBA PNG. Use about ten olive and sage leaves, connected fine stems and open gaps of different sizes between leaves. Keep silhouettes crisp with gently antialiased edges and at least 5 percent fully transparent padding on each side. Omit outlines, drop shadows, lettering and symbols. Keep the background genuinely transparent without painting a checkerboard. Show a single isolated cluster.
```

Check the actual dimensions and channels after generation. Some tools ignore size, tiling or transparency requests. White pixels or a drawn checkerboard in an RGB image are still opaque.

## 2. Compare a local upscale

**Real-ESRGAN takes images as input. It does not accept text prompts.** Its output estimates fine detail. That detail cannot establish what was present in an earlier image. Check that your input and model are suitable for the intended use. This guide includes no program or model.

1. Start with a copy of an opaque 256 × 256 material you created. Make a conventional 1024 × 1024 resize as a baseline and keep the input untouched.
2. If you already have a Windows NCNN Vulkan build supporting these options and the corresponding model, try this in a separate test directory. Use `sample.png` as input. Check that the output name is free first.

   ```powershell
   .\realesrgan-ncnn-vulkan.exe -i sample.png -o sample-x4.png -n realesrgan-x4plus -s 4
   ```

3. Confirm the result is 1024 × 1024. Compare it with the baseline at equal size. Watch for blocks, bright halos or invented patterns. For a repeating tile, try padding each edge with pixels from its opposite edge before scaling. Crop to the center using the same scale factor.
4. **Handle transparency separately.** Save the alpha channel. Extend foreground colors into neighboring fully transparent pixels before processing RGB to avoid dark or white fringes. Use linear interpolation for soft alpha and nearest neighbor for a strict binary mask. Restore alpha at the same dimensions and offset. Inspect against black and white. Avoid upscaling an entire atlas as one image.

## 3. Prompt for a coding assistant

Copy just the text. Have the code create its test images. Review the code before running it offline in a disposable directory.

```text
Write a Python 3.10+ command-line utility to inspect PNG materials that I own or have permission to process. Use the standard library and an existing local installation of Pillow. Supply complete code, a minimal usage example and unittest tests. Keep it offline. Never download dependencies or models, invoke external commands, read game directories, modify inputs or build game packages.

Support --input, --output, --kind tile|cutout and --scale 1|2|4. Default to a report only. Create a new output folder only with --write. Accept a single RGB or RGBA PNG. Reject links, existing output directories, overlapping input and output, multi-frame files, indexed images and excessive dimensions. Check the header and estimate memory before decoding or allocating large images. On failure, return a concise reason and nonzero exit status without printing full paths. Omit personal image metadata from outputs.

Produce a conventional resize for comparison and a JSON report with dimensions, mode, alpha range, fractions of fully and partly transparent pixels, and estimated RGBA8 bytes. Preserve aspect ratio. Use Lanczos for RGB. Premultiply soft alpha before resizing and convert back to straight alpha afterward. Provide an explicit nearest-neighbor option for binary masks. Preserve color space information and report unsupported profiles instead of proceeding.

For tile mode, wrap the padding and crop to the target size after scaling. Report mean absolute differences between adjacent pixels across left/right and top/bottom seams separately. Compare those values with internal adjacent pixel differences in the same channels and units. Do not require identical outermost pixels. Produce a 3 × 3 preview and a half-width and half-height cyclic shift preview with bounded memory use.

For cutouts, retain transparent padding and skip tiling. Preview on black and white, compare visible area fractions before and after scaling and stop if transparency disappears. Check each output’s dimensions and channels. Generate tests for a periodic gradient, a deliberate seam, a fully transparent image, a soft-edged circle and a binary mask. Test existing output paths, excessive dimensions, damaged files and unchanged input hashes. Distinguish manual review warnings from read or write failures. Make no claims of game compatibility.
```

## 4. Review the result

| View | What to check |
| --- | --- |
| A 3 × 3 grid and a half-tile shift | Bright seams near the center, repeated spots or blocks |
| Black and white backgrounds at half and quarter size | Dark or light fringes, filled gaps or missing stems |
| Side by side at display size | Visible improvements, distracting grain or moiré |
| Memory estimate | One uncompressed RGBA8 level takes width × height × 4 bytes. A 256² image needs about 0.25 MiB and a 1024² image about 4 MiB. Multiplying both sides by four gives sixteen times as many pixels. Mipmaps, previews and working buffers need additional space. |

Keep the smaller image when the difference is negligible. Before integrating with your own renderer, check UV coordinates, sampling, color space, mipmaps, atlas padding and device limits. An image check covers only the properties examined here.
