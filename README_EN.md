# Blender Rope Modeling & Animation Add-on | Multi-Strand Rope Studio

**A procedural multi-strand rope modeling, curve rigging, bone control, and animation add-on for Blender.**

Keywords: Blender add-on, Blender rope addon, procedural rope modeling, multi-strand rope, curve rigging, bone rigging, Blender animation.

- Current source version: **v1.9.7**
- Blender version declared in the add-on metadata: **5.0.0**
- Status: documentation is based on source inspection; Blender runtime validation is pending.

## Features

- Procedural multi-strand mesh generation with adjustable rope length, strand count, helix radius, strand radius, twist density, growth, sampling, and end caps.
- Multiple independent rope model configurations and per-strand parameters.
- Independent curve rig: create a duplicated control curve, refresh the bound rope, and unbind to restore the original source curve.
- Bone-chain generation along the rope path, configurable bone count, smoothed neighboring vertex weights, and weight rebuilding.
- Separate non-deforming controller bones for head, tail, and intermediate control.
- Virtual matrix duplication with per-copy transforms and procedural offsets.
- Material presets, emission controls, and per-strand hue variation.
- Editable animation presets, weaving-growth animation, keyframe insertion, and shape-key baking.
- Chinese / English UI and collapsible feature panels.

## Installation

1. Download the add-on `.py` file from this repository or a release.
2. In Blender, open **Edit → Preferences → Add-ons**.
3. Select **Install from Disk**, choose the Python file, and enable the add-on.
4. Open the 3D Viewport sidebar with **N** and select **绳索工具 / Rope Tools**.

See [Installation](docs/installation.md).

## Development and validation

Feature descriptions are derived from the v1.9.7 source. They are not a claim that all workflows have passed Blender 5.0 runtime testing.

Priority regression areas include repeated curve edits and refresh, normal viewport transform behavior after binding/unbinding, bone/controller rebuilds, animation start-frame behavior, baking, and save/reopen persistence.

See [Testing](docs/testing.md) and the [Roadmap](docs/roadmap.md).

## License

No open-source license has been selected. All rights are reserved unless and until a license is explicitly added.
