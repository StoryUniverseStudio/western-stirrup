# Western stirrup

An adjustable western stirrup for Blender, wide and covered in sewn leather.

![Narrow, normal and wide stirrups](images/shapes.jpg)

- **Covered in leather:** wrapped round the edges, with two rows of modelled stitches
- **Any size:** narrow or wide, for different saddles and feet
- **Worn:** creases, rubbed edges and dirt
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

1. **For an adjustable one,** open `Western stirrup.blend`, or append the **Western stirrup** object to your scene. Select it and change the settings in its Geometry Nodes modifier.
2. **For a common size,** use the settings under [Common sizes](#common-sizes).
3. Replace the two placeholder materials. The pictures here show **Smooth tan leather** and **White thread** from [Tooled leather](https://github.com/StoryUniverseStudio/leather-tooled).

**For a finished saddle,** use [Western riding saddle](https://github.com/StoryUniverseStudio/western-riding-saddle).

Made and tested in Blender 5.3. Older versions haven't been tested.

## Settings

| Setting | What it does |
|---|---|
| Width, Height | The size outside |
| Top width | Front to back, where the strap goes |
| Tread width | Front to back, under the foot |
| Thickness | Of the wood and leather together |
| Stitch, Stitch inset | From one stitch to the next, and from the edge |
| Seed | A different one for each number |
| Creases, Edge wear, Dirt | How worn it is |
| Leather, Thread | The materials |
| Detail | Hero, Standard or Background |

## Common sizes

These are settings, not finished files. Each one is under `presets` in [asset.json](asset.json), so you can set the same numbers yourself, or have a finished shape made. For that you need [Asset format](https://github.com/StoryUniverseStudio/asset-format) in a folder beside this one:

```
blender -b --factory-startup --python-exit-code 1 -P ../asset-format/compile.py -- asset.json --library .. --make "western-stirrup:Hero"
```

| Piece | Size | For |
|---|---|---|
| Western stirrup | 7.6 cm tread | Most western saddles |
| Narrow western stirrup | 5 cm tread | Lighter saddles |
| Wide western stirrup | 12 cm tread | Long days of riding |

Names, sizes and origins match at every level, so you can swap one level for another.

## Detail levels

![Hero, Standard and Background versions](images/detail-levels.jpg)

| Level | Faces on Western stirrup |
||---|---|
| Hero | 31,064 |
| Standard | 2,532 |
| Background | 160 |

![Close-up at Hero detail](images/close-up.jpg)

## Using your own materials

- Five point attributes, from 0 to 1, are there for your materials to use: `edge`, `wear`, `cavity`, `grime` and `tone`.
- The UV map is called `UVMap`. One unit is 1 metre.

## Where the design comes from

It's modelled on a well-used western saddle from the 1990s. It isn't a copy of any maker's design, and the sizes are estimates.

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None are included. The pictures use [Tooled leather](https://github.com/StoryUniverseStudio/leather-tooled), made from the texture below with its colour changed. The carving on it is original.

The leather texture is from [Poly Haven](https://polyhaven.com/), made by Rob Tuytel and released under CC0. No credit is required, but it's deserved.

| Used for | Texture | Original | Downloads used |
|---|---|---|---|
| Leather | Brown Leather | [Poly Haven](https://polyhaven.com/a/brown_leather) | 8K JPG: [colour](https://dl.polyhaven.org/file/ph-assets/Textures/jpg/8k/brown_leather/brown_leather_albedo_8k.jpg), [normal](https://dl.polyhaven.org/file/ph-assets/Textures/jpg/8k/brown_leather/brown_leather_nor_gl_8k.jpg), [roughness](https://dl.polyhaven.org/file/ph-assets/Textures/jpg/8k/brown_leather/brown_leather_rough_8k.jpg) |

See [Poly Haven's licence page](https://polyhaven.com/license) for their terms.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, chose the textures, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.
- **What isn't from this process:** the leather texture, which is from Poly Haven, as credited above.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.1.0:** finished files are no longer stored here. Their settings are under `presets` in `asset.json`, and [Asset format](https://github.com/StoryUniverseStudio/asset-format) makes them. The script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The adjustable file is the same
- **1.0.0:** first version
