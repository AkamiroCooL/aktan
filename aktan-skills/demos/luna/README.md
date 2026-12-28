# LUNA / 24 h laundry

A five-second vertical tracking shot built in Blender 5.1. The camera travels past a wire basket towards a neon sign. Chrome, ceramic tile and tinted doors reflect the same warm and cool lights from different angles.

[Watch the film](Luna.mp4) · [Open the editable Blender scene](Luna.blend)

[![First frame of LUNA, a coin laundry at night](cover.jpg)](Luna.mp4)

## Creative brief

> $aktan-director Build a night laundromat in Blender. Frame a vertical aisle with steel washers on the right. Contrast cool window light with a warm vending machine. Check the start, midpoint and end before rendering.

[Director](../../skills/aktan-director/SKILL.md) selected [Cinematic realism](../../skills/aktan-cinematic-realism/SKILL.md). This example uses local Blender Python. No MCP server, external textures or accounts are required.

The camera moves 1.55 m forward and 0.42 m sideways at a height of 1.18 m. A 21 mm lens keeps the sign in view as the basket moves towards the frame edge. Compare frames 1, 60 and 120 for clearance and reflections.

## Rebuild

Use Blender 5.1, Python 3 and FFmpeg with H.264 and AAC. Copy the three scripts to a **new empty working directory**, then run the following commands there. The first command creates a fresh scene and writes Luna.blend. Running it in the Blender UI would clear open work.

```sh
blender -b --factory-startup --python-exit-code 1 -P scene.py
blender -b --factory-startup Luna.blend -a
python ambience.py
python finish.py
```

The default scene renders on CPU. For the published version we used Cycles with 24 samples, an RTX 4050 and OptiX denoising. Hardware and denoising can affect the result. The editable file contains the camera animation and geometry. The separate Python scripts synthesize stereo machine sounds, add glow and edge shading, then encode the video. The output is 720 × 1280 at 24 fps.

## По-русски

В файле Luna.blend можно менять камеру, материалы, вывеску и свет. Для проверки открой вид из камеры и сравни кадры 1, 60 и 120. Звук и свечение добавляются в финальный MP4 отдельно. Если меняешь только звук, достаточно пересобрать аудио и запустить финальную сборку с сохранёнными кадрами в отдельной папке.
