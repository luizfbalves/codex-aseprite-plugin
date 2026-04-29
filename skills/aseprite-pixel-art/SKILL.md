---
name: aseprite-pixel-art
description: Generate pixel art assets for Aseprite from chat prompts. Use when the user asks to create pixel art, sprites, 8-bit art, 16-bit art, tiles, icons, characters, props, or Aseprite-compatible PNG assets.
---

# Aseprite Pixel Art

Use this skill when a user asks for pixel art that should work well with Aseprite.

## Goal

Turn prompts like "create a 32x32 pixel art knight" into concrete files:

- A PNG with nearest-neighbor scaled pixels and no grid lines.
- A sparse JSON source file containing exact pixel coordinates and colors.
- Optionally, a Lua script that recreates the sprite inside Aseprite.

## Relationship To `generate2dsprite`

This plugin can be composed with the `generate2dsprite` skill at agent-planning time.

Use `generate2dsprite` when the user wants:

- higher-detail generated sprites from a natural-language prompt;
- character, creature, NPC, spell, projectile, impact, prop, summon, or FX assets;
- animation sheets, frame extraction, transparent GIFs, or QC metadata;
- image-generation-based sprite output instead of hand-authored sparse pixel coordinates.

After `generate2dsprite` produces transparent PNGs, sheets, frames, or GIFs, this Aseprite skill should handle the Aseprite compatibility layer:

- keep outputs as PNG/GIF files that Aseprite opens directly;
- generate a Lua import script when useful;
- package generated scripts or helpers into an Aseprite extension when requested;
- document the asset dimensions, frame grid, anchor, and import notes.

Do not imply that the Aseprite plugin itself calls another plugin at runtime. The composition happens in Codex: the agent chooses `generate2dsprite` for asset generation, then uses this plugin's scripts and conventions to make the result Aseprite-ready.

## Output Rules

- Default to transparent background for sprites, characters, items, icons, and props.
- Use the requested logical size exactly, for example `32x32`.
- Keep palettes constrained, normally 4-10 colors.
- Avoid gradients, soft shadows, blurry edges, and anti-aliased brushwork.
- Prefer readable silhouettes, 1-pixel outlines, and intentional clusters.
- Save both the source JSON and rendered PNG when creating assets.
- For Aseprite compatibility, render as PNG and optionally write a Lua import script.

## Generation Workflow

1. Parse the prompt for subject, size, style, pose, palette, and background.
2. Choose the generation route:
   - For small, exact, icon-like assets, design sparse pixel data with `x`, `y`, and `color`.
   - For richer sprites or animations, use `generate2dsprite`, then adapt its transparent output for Aseprite.
3. Write a JSON file using this shape:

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

4. Render with the bundled helper:

```bash
python3 plugins/aseprite/scripts/render_pixel_art_asset.py input.json \
  --png output.png \
  --lua output.lua
```

5. Show the PNG to the user with a Markdown image tag using the absolute file path.
6. Mention the Aseprite-ready files created.

## Lua Import Script

When `--lua` is used, the helper writes a Lua script that creates a new `Sprite(width, height, ColorMode.RGB)` and draws all non-background pixels into an image cel. The user can run that script in Aseprite when they want the generated art recreated inside the app rather than opened as a PNG.

## When To Use Image Generation

For user requests that need a higher-fidelity concept, generate or sketch the concept first, then convert it into sparse pixel-grid data before final delivery. The final Aseprite-compatible artifact should still be a hard-edged PNG at the requested logical resolution.
