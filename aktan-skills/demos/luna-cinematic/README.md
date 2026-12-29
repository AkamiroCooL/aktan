# LUNA / Nocturne

[Film · 1080 × 1920](Luna-Nocturne.mp4)  ·  [Compare both cuts](Luna-Compare.mp4)  ·  [Editable Blender 5.1 scene](Luna-Nocturne.blend)

[![Original and Nocturne at the same point in the shot](compare.jpg)](Luna-Compare.mp4)

## From a lighting brief to a Blender file

We connected Codex to Blender 5.1 through [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) 2.7.0, read the active scene, then ran the geometry and lighting changes on a copy. Both versions are five seconds at 24 fps. [The original](../luna/README.md) remains separate.

| Detail | First version | Nocturne |
|---|---|---|
| Camera | 21 mm, fixed height | 23.5 mm, slight rise, focus moves from 4.5 m to 7.47 m |
| Washers | Flat tinted discs | Convex coated windows, chrome trim, hardware and control labels |
| Floor | Regular ceramic tiles | Procedural roughness, microrelief and clear coat |
| Sign | Filled type | Individual neon tubes, brackets and a light on the backing panel |
| Street | Distant building silhouettes | Storefronts, wet pavement, droplets and a moving headlight reflection |
| Audio | Mechanical room tone | Stereo room tone with a passing vehicle |

Frame 1 establishes the aisle. Near frame 60 a warm reflection travels across the cooler tiles. Frame 120 settles on the sign. Compare the highlights on the first row of washer doors as the basket crosses the left edge.

## Edit or rebuild

Open the supplied .blend directly to edit the result. All geometry, materials and camera keyframes are local. The final glow, grain and sound are applied during encoding. Keep the scripts and rendered frames separate from your original files.

To recreate the scene from scratch, put a copy of the [original Luna.blend](../luna/Luna.blend) and the three Python scripts in an empty directory. Run these commands from that directory with Blender 5.1, Python 3 and FFmpeg available.

```sh
blender -b --factory-startup Luna.blend --python-exit-code 1 -P nocturne.py
blender -b --factory-startup Luna-Nocturne.blend -a
python ambience.py
python finish.py
```

If starting with Luna-Nocturne.blend, skip the first command. The exported video used Cycles with 20 samples, OptiX denoising and a 180°-style shutter (0.45 frame). The editable file defaults to 24 samples. The CLI rebuild works without MCP. The installer for AKTAN Skills does not install Blender, its add-on or any MCP server.

## По-русски

Открой Luna-Nocturne.blend в Blender 5.1 и перейди в вид камеры. В коллекциях 09–15 находятся дополнительные источники света, панели машин, улица, вывеска и детали интерьера. Для сравнения открой Luna-Compare.mp4. Слева первая версия, справа обновлённая. Звук и свечение собираются отдельно на этапе экспорта.
