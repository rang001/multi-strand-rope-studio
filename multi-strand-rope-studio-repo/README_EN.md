# Multi-Strand Rope Studio

**A Blender add-on for multi-strand rope modeling and animation.**

[简体中文](README_CN.md) | [Project overview](README.md)

## Overview

Multi-Strand Rope Studio is a Blender add-on project focused on multi-strand rope creation and an integrated workflow for path curves, armature binding, controllers, animation, and planned future simulation tools.

> **Development status:** Actively developed. v1.9.7 is a development build and has not been fully runtime-validated across Blender versions. Back up your projects and test in a disposable file first.

## Current version: v1.9.7

The current codebase is intended to provide:

- Multi-strand rope generation and per-strand settings.
- Curve-path workflow and curve rigging tools.
- Armature generation, bone binding, and weight workflow.
- Bone controller generation and management.
- Collapsible feature sections to reduce sidebar clutter.
- Existing material, duplication, animation, and baking workflows carried forward by the project.

Actual availability and stability should be checked in Blender. Rigging, controller, and automatic-refresh behavior still require runtime validation.

## Installation

1. Download the `.py` add-on file from `releases/v1.9.7/`.
2. In Blender, open **Edit → Preferences → Add-ons → Install from Disk** (the wording may differ by version).
3. Select the `.py` file and install it.
4. Enable Multi-Strand Rope Studio in the add-ons list.
5. Return to the 3D Viewport, press `N` to open the sidebar, and locate the add-on panel.
6. Test in a new project and save a backup before using rigging or animation features.

## Blender compatibility

The current development target is Blender 5.0. This does not guarantee compatibility with every Blender 5.x release. When reporting an issue, include the exact Blender version, operating system, reproduction steps, and console traceback.

## Roadmap

Planned work includes improved bone controls, IK/FK, Spline IK, rope simulation, material and weave options, animation caching, and export workflows. See the [roadmap](docs/roadmap.md). Roadmap items are plans, not claims of implemented functionality.

## Bug reports

Please include the Blender version, OS, add-on version, minimal reproduction steps, expected and actual results, and screenshots or a full Python traceback where possible. Do not upload confidential project files.

## License

No open-source license has been selected yet. Public repository visibility does not grant permission to redistribute, modify, or reuse the code. The project owner should select and add a license before announcing an open-source release.
