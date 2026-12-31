# Western stirrup: notes for AI agents

An adjustable leather-covered stirrup. It's made for Blender only, with geometry nodes. `README.md` explains every setting to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

## Files

| File | What it is |
|---|---|
| `Western stirrup.blend` | The adjustable model. The node group is called `Western stirrup` |
| `asset.json` | The version. It needs no other repositories. [Format](https://github.com/StoryUniverseStudio/asset-format) |

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Western stirrup.blend", link=False) as (src, dst):
    dst.node_groups = ["Western stirrup"]
group = dst.node_groups[0]
obj = bpy.data.objects.new("My piece", bpy.data.meshes.new("My piece"))
bpy.context.scene.collection.objects.link(obj)
mod = obj.modifiers.new("Western stirrup", "NODES")
mod.node_group = group
ids = {s.name: s.identifier for s in group.interface.items_tree
       if s.item_type == "SOCKET" and s.in_out == "INPUT"}
settings = {"Tread width": 0.10, "Detail": "Standard"}
for name, value in settings.items():
    getattr(mod.properties.inputs, ids[name]).value = value
```

- Set values through `modifier.properties.inputs`, as above. In Blender 5.3 the older `modifier["Socket_2"]` way fails.
- Find inputs by name, not number. The numbers can change between versions.
- Units are metres.

## What to rely on

- **Origin:** in the middle of the top bar. The stirrup hangs below it, along -Z.
- **Direction:** the foot goes in along X. The strap goes under the top bar, which runs along Y.
- **The top bar** is about 0.0075 m thick each way from the origin at the default **Thickness**.
- **Overlapping closed pieces** in one mesh: the body and every stitch.
- **Background** has no stitches.
- **Materials:** two slots, set through the **Leather** and **Thread** sockets.
- **Attributes:** `edge`, `wear`, `cavity`, `grime` and `tone`, on points, 0 to 1.
- **UVs:** `UVMap`, where 1 unit is 1 metre.
- **Detail levels:** Hero, Standard and Background share the same names, sizes and origins, so they can be swapped.

## Change it

The script is `western-stirrup/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Common sizes are `presets` in `asset.json`. Look at it close up and from a few metres away, at all three detail levels.
