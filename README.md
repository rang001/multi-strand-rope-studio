# Blender 绳索建模与动画插件 | Multi-Strand Rope Studio

**Blender Add-on · Procedural Multi-Strand Rope Modeling, Rigging & Animation**

[简体中文](README_CN.md) · [English](README_EN.md)

Multi-Strand Rope Studio is a **Blender add-on** for procedural multi-strand rope modeling, curve-driven paths, rigging, editable animation, matrix duplication, and material setup. 中文关键词：Blender 插件、绳索建模插件、多股绳索、曲线绑定、骨骼绑定、Blender 动画插件。

> Current source version: **v1.9.7**  
> Blender target declared by the add-on: **5.0.0**  
> Validation status: source reviewed for feature documentation; Blender runtime verification is still pending.

## Highlights

- Procedural multi-strand rope meshes with adjustable strand count, radius, helix, twist, path sampling, and end caps.
- Independent rope model configurations and per-strand controls.
- Independent curve-rig workflow: duplicate the source path into a control curve, refresh the binding, and restore the original path when unbinding.
- Bone rig generation along the rope path, adjustable bone count, smoothed neighboring vertex weights, and non-deforming controller bones.
- Editable animation presets, weaving-growth animation, keyframe insertion, and shape-key baking.
- Virtual matrix copies with per-copy transform and procedural overrides.
- Material presets and per-strand color variation.
- Chinese / English UI and collapsible feature panels.

## Installation

1. Download the add-on Python file from the repository (or a tagged release when available).
2. In Blender, open **Edit → Preferences → Add-ons**.
3. Choose **Install from Disk**, select the `.py` file, and enable the add-on.
4. Open the 3D Viewport sidebar with **N**, then select the **绳索工具 / Rope Tools** tab.

See [Installation](docs/installation.md).

## Documentation

- [简体中文说明](README_CN.md)
- [English documentation](README_EN.md)
- [Feature overview](docs/features.md)
- [Development roadmap](docs/roadmap.md)
- [Testing and known limitations](docs/testing.md)
- [Changelog](CHANGELOG.md)

## Project status

v1.9.7 is the current development source version represented by the submitted source file. The feature descriptions in this repository are based on code inspection. They do not imply that every workflow has passed Blender 5.0 runtime testing.

The next development focus is to harden curve-rig and bone-controller workflows, add IK/FK controls, and expand regression coverage before moving on to physics simulation.

## License

No open-source license has been selected yet. Unless a license is added, all rights remain reserved by the copyright holder.
