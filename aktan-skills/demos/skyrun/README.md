# LAVA RUN · Save Kitty

[Watch the 15-second film](AKTAN-Lava-Run.mp4)

![One frame each second](check.jpg)

Original block-style 3D animation for AKTAN Director. The runner crosses collapsing platforms and rescues a kitten. No game footage or extracted game assets. Open Generative AI via MCP rendered the sunset with DreamShaper 8 at 512×768, seed 202, 22 steps. Real-ESRGAN enlarged it 4×. The processed sky is included.

Rebuild in this directory on Windows with Python 3.12, OpenGL 3.3, Arial Black and FFmpeg on PATH.

    python -m pip install moderngl glcontext numpy Pillow
    python film.py
    python mix.py

film.py renders the geometry, lighting, animated lava, characters and HUD into silent.mp4. mix.py synthesizes stereo effects and creates AKTAN-Lava-Run.mp4 at 720×1280, 24 fps. Running film.py preview instead writes a smaller test sheet to check.jpg. No model downloads are required to render from the included sky.
