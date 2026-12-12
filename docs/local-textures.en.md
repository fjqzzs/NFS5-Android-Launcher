# Local HD textures for PC 3.0 and 3.5 data

[Overview](../README.en.md) · [简体中文](local-textures.zh-CN.md) · [Tool](../tools/local_textures.py) · [Original material prompts](texture-prompts.en.md)

## Copy this task

**[Open AI-TEXTURES.txt](../AI-TEXTURES.txt)** and paste the entire file into your local AI agent. Open the extracted tools project so the agent can use `tools/local_textures.py`. All paths come from your choices. An image-only chatbot cannot inspect or write a local folder.

The first question is “Where is your game data stored?” Choose one folder to scan and tell the agent whether to save in the Android launcher’s data folder or in a PC copy for later transfer. The agent should wait for your answer.

### What happens after you choose a folder

| Situation | Next step |
| --- | --- |
| You chose the game folder or a parent | Run a read-only scan. A single dot in the results means the chosen folder itself. |
| Multiple copies, unclear version or incomplete scan | Review the candidates and explicitly choose a root or narrow the search. |
| ZIP, disc image or installer | Select the extracted game folder. The scanner does not open archives. |
| You chose `texpack-local` itself | Authorize the adjacent game root before inspecting it. Use only one `texpack-local` level. |
| Android path or connected device unavailable to the agent | Grant access to that specific folder or choose a local staging copy. Report staged files separately from installed files. |
| Existing files or no write permission | Leave existing files intact. Review conflicts, space and permissions before continuing. |

The only final folder is **`texpack-local/` inside the selected game root**, beside `GameData/` and `FEData/`. The original Windows game does not load this folder. On Android b19 use **Optional local textures** on the launcher's data management screen. Keep the old `texpack/` and all PC data intact.

## Where to look

Select the folder containing `Porsche.exe`, `install.txt`, `GameData/` and `FEData/` together. If an archive has a top-level `NFS5/` folder, use that level after extraction. Both PC samples use these locations.

| Target | Examples relative to the game root | Check |
| --- | --- | --- |
| Roads, rails and buildings | `GameData/Track/alps.fsh`, `GameData/Track/coastal.fsh` | Match the race course. Both samples have 15 FSH files at this level. |
| Sky and distant scenery | `GameData/Track/Sky/Coastal.fsh` | Check the sky separately. |
| Cars and interiors | `GameData/CarModel/356aD.fsh`, `356aL.fsh`, `356a.tpg` | Check car and viewpoint. TPG files are not image inputs. |
| Instruments and HUD | `GameData/DashHud/speedKN.fsh` | Preserve fine digits and transparent markings. |
| Shared effects | `GameData/Render/common.fsh`, `particle.fsh` | Skip smoke and lights in the pilot. |
| Menus and previews | `FEData/Art/BackButton.fsh`, `FEData/TrackArt/coastal.fsh` | Race surfaces live under GameData. |

`version.txt` is a label. The tool compares the full executable SHA-256 with two known PC samples. Other regions and modified versions can return `unknown`. The fingerprint does not validate the rest of the installation. The 3.0 sample had 84 car FSH and 40 TPG files. The 3.5 sample with additional cars had 92 and 44. Counts vary with installed content. Leave `.fsh.orig` and `.fsh.enhanced` backups alone. Use the active `.fsh` as a reference. The 3.5 label alone says nothing about track enhancement.

**Why supply a page?** FSH files are containers. Some images are packed together at runtime, so the renderer may look up one complete page containing several parts. Use an unscaled matching page supplied by its creator or exported with an authorized authoring tool. Place permitted inputs in a separate private folder. The tool does not extract images from FSH, TPG or executables. A directory listing and text prompt cannot recover all 1,652 historical pack entries.

## Tool reference for local agents

Run `tools/local_textures.py` from the trusted tools project with Python 3.10 or newer and `-B`. Pass each discovered path as a separate argument. Avoid parent references, links, drive roots and network shares. Image processing needs Pillow 10 or newer. The player does not need to edit a command template.

1. **Find candidates.** Use `--scan` with the approved folder alone. It returns JSON and writes nothing. The maximum depth is three levels below the selected directory. The budgets are 1,000 directories and 20,000 entries. Read `candidates`, `truncated`, `errors` and `archives` even if the exit code is zero. Resolve `path` and `target` relative to the selected directory independently. Never append `target` to `path`. A `present` folder still needs a write and conflict check.
2. **Inventory.** Use `--game` with the confirmed root alone. Compare the executable sample with the label. Identify which assets fit the authorized pages. Do not open the PC executable as a program.
3. **Normalize a sample.** Use `--game` with the confirmed root, `--pages` with a separate folder holding the approved input, and `--source` with a new, absent folder outside the game and input. Accept square 64, 128 or 256 pixel RGB/RGBA 8-bit PNGs or uncompressed 32-bit BGRA BMPs with a 54-byte header and meaningful alpha. The tool masks transparent regions and removes duplicates.
4. **Generate detail.** Create an empty detail folder. Use an approved local model, preserving the filename. [Real-ESRGAN NCNN Vulkan](https://github.com/xinntao/Real-ESRGAN-ncnn-vulkan#-usages) uses `-i` for normalized pages, `-o` for the detail folder, `-m` for installed models and `-n realesrgan-x4plus -s 4 -f png` for this trial. The model takes images. Use the English brief below with an image-conditioned model or as a checklist.

```text
Upscale this authorized texture page to four times its width and height. Return one flat PNG.
Keep every region at its original relative coordinates. Preserve orientation, margins, colors, brightness and transparency. Do not add text, logos, shadows, reflections or objects.
Roads and walls — refine existing grain. Keep markings and wear aligned. Wrap only individual repeating tiles.
Body and interior — preserve panel edges, stitching and metal grain. Prevent color bleed between regions.
Foliage and fences — preserve fine stems, rods and holes. Avoid dark or white fringes.
Sky — retain clouds, gradients and the horizon. Avoid halos and added noise.
Instruments and menus — leave digits, arrows, lettering and tick marks unchanged. Skip uncertain pages.
```

5. **Install.** Use `--game` with the confirmed writable root, `--source` with the normalized pages and `--detail` with the corresponding larger PNGs. Omit `--output`. The tool derives the only allowed destination. Top-level PNG names must correspond one to one. The tool stops on duplicate identities, malformed pairs or totals above 2,048 entries. Use fresh batches and omit any previously verified pages.

| Original | Accepted square detail size | Final RGB PNG |
| --- | --- | --- |
| 64 × 64 | 256 | 256 × 256 |
| 128 × 128 | 256 or 512 | 256 × 256 |
| 256 × 256 | 512 or 1024 | 512 × 512 |

Example name — `ai_1234abcd_64_256x256.png`. The ID uses hex characters 9 through 16 of SHA-256 over row-major RGB from the original page followed by the low byte of its width. Treat pixels with alpha below 128 as black. In-game transparency still comes from the original. Test wrapping on individual repeating tiles only.

## Deployment and verification

The original Windows game does not load this directory. These files are staged for Android b19. Find **Optional local textures** on the launcher's data management page. Place files directly in the displayed directory, for example `texpack-local/ai_1234abcd_64_256x256.png` relative to the chosen game root. Leave the old `texpack/` untouched. There is no automatic migration. This repository includes no APK.

1. Confirm file names, byte counts and SHA-256 on both devices.
2. Cold-start HD or Ultra. Classic skips local pages. Inspect the same viewpoint for seams and flicker. Use a 3 × 3 preview only for individual tiling materials.
3. In a test `hle.log`, a listed PNG confirms indexing. Look for `matches an entry` with the expected filename and `its own page`, followed by `drawn from the pack` for that same object. Flag `layout only` for review. A `texdump.txt` file or `NFS5_TEXPACK` override in `env.txt` can affect loading. Report the issue without disclosing or changing settings. Without logs or access to the scene, record the result as unverified. The launcher's original and enhanced track counts refer only to FSH files.
4. To roll back, close the game and move only this batch's new files with matching checksums to a backup outside the game folder. Restart to verify. Leave all FSH files unchanged.
