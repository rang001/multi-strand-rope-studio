# v1.9.7 Feature Overview

This document describes features found in the submitted v1.9.7 source code.

## Modeling

- Procedural multi-strand mesh generation along a sampled curve.
- Global controls: rope length, helix radius, strand radius, twists per meter, growth progress, twist multiplier, spin angle, path samples, ring segments, subdivision, and end caps.
- Per-strand controls: length scale, radius scale, helix scale, and phase offset.
- Multiple named rope model entries.

## Curve rig

- Creates a separate control curve from the current path and stores references to the source and rig curves.
- Supports refresh and unbind operations.
- Includes an option to lock topology-related controls while bound.
- Uses dependency-graph updates and a quiet-period timer to defer curve refresh after editing activity.

## Bone rig and controllers

- Creates a deform bone chain along the current rope path.
- Assigns vertex weights based on longitudinal mesh position and smooths influence between neighboring bones.
- Allows rebuilding weights without rebuilding the bone chain.
- Creates separate controller bones for head, tail, and intermediate positions.
- Controller bones are connected to selected deform bones through pose constraints.

## Matrix array

- XYZ copy counts, spacing, centering, rotation step, scale step, twist step, phase step, and growth step.
- Individual copy enable, transform, twist, phase, and growth overrides.
- Fast transform-only update path for copy transforms.

## Materials

- Existing material assignment or built-in presets: hemp/fabric, gold/copper, steel cable, silk/nylon, and neon glow.
- Base color, roughness, metallic, emission strength, and per-strand hue variation.
- Apply, clear, and popup material workflows.

## Animation

- Six editable presets: growth weave, spin, pulse, unwind, strand reveal, and twist loop.
- One-click weaving-growth animation.
- Single-property keyframe insertion.
- Animation baking to shape keys.
- Action F-curve helpers include compatibility branches for legacy and layered Action APIs.

## UI

- Chinese and English language toggle.
- Main model controls and independent subpanels.
- Curve rig, bone rig/controller, global parameters, per-strand parameters, matrix, material, and animation panels are marked collapsed by default.
- Each strand's parameter group can be expanded independently.
