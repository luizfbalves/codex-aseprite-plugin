# Aseprite Codex Plugin

This Codex plugin helps build Aseprite scripts and installable `.aseprite-extension` packages.

It includes:

- `skills/aseprite-extension-dev/SKILL.md`: guidance for Aseprite Lua scripting and extension packaging.
- `skills/aseprite-pixel-art/SKILL.md`: workflow for generating pixel art PNGs and Aseprite Lua import scripts.
- `scripts/create_aseprite_extension.py`: a local scaffold/packaging helper.
- `scripts/render_pixel_art_asset.py`: render sparse pixel-grid JSON to PNG and optional Aseprite Lua.

## Create a starter Aseprite extension

```bash
python3 plugins/aseprite/scripts/create_aseprite_extension.py my-extension --output /tmp
```

This creates:

- `package.json`
- `main.lua`
- `README.md`

## Package an extension

```bash
python3 plugins/aseprite/scripts/create_aseprite_extension.py my-extension --output /tmp --package
```

The package command writes `/tmp/my-extension.aseprite-extension`.

Install it in Aseprite from `Edit > Preferences > Extensions > Add Extension`, or double-click the extension on platforms where Aseprite is registered for that file type.

## Generate a pixel art asset

Create a sparse pixel JSON file:

```json
{
  "width": 32,
  "height": 32,
  "background": "transparent",
  "pixel_size": 16,
  "pixels": [
    { "x": 15, "y": 4, "color": "#D8DEE9" }
  ]
}
```

Render it:

```bash
python3 plugins/aseprite/scripts/render_pixel_art_asset.py knight.json \
  --png knight.png \
  --lua knight.lua
```

Open `knight.png` directly in Aseprite, or run `knight.lua` from Aseprite to recreate the sprite as editable pixel data.

## Compose with `generate2dsprite`

For prompts like:

```text
Create a 32x32 pixel art knight for Aseprite.
```

Codex can use two skills together:

1. `generate2dsprite` creates the sprite or animation asset, including transparent PNGs, frame sheets, GIF previews, and QC metadata.
2. This Aseprite plugin makes the output Aseprite-ready by preserving PNG/GIF compatibility, generating optional Lua import scripts, or packaging helper scripts as an Aseprite extension.

The Aseprite plugin does not call `generate2dsprite` at runtime inside Aseprite. The composition happens in Codex while handling the chat request.

## References

- Aseprite API: https://www.aseprite.org/api/
- Aseprite Plugin API: https://www.aseprite.org/api/plugin
- Aseprite Dialog API: https://www.aseprite.org/api/dialog
