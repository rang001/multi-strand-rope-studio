# Development Roadmap

The roadmap below is a forward-looking plan. Planned features are not part of v1.9.7 unless explicitly listed in the feature overview.

## Current baseline — v1.9.7

Source includes:
- Independent curve control rig with refresh and unbind operations.
- Bone-chain generation and vertex-weight assignment / rebuild.
- Separate head, tail, and intermediate controller bones.
- Collapsible panels for curve rig, bone rig, global parameters, per-strand parameters, matrix, materials, and animation.
- Editable animation presets and shape-key baking.

## Phase A — Rig control hardening

### v1.9.8 — IK control foundation
- Add an IK-based control workflow for rope rigs.
- Define stable controller placement and chain settings.
- Add clear rebuild / reset behavior and regression tests.

### v1.9.9 — FK control workflow
- Improve direct rotation control of rope segments.
- Add predictable hierarchy and naming.
- Preserve compatibility with existing deform bones.

### v1.9.10 — IK / FK switching
- Add a clear switching workflow between IK and FK.
- Define how pose continuity is maintained during switching.
- Validate keyframe editing and save/reopen behavior.

### v2.0.0 — Integrated rig control system
- Consolidate controller creation, IK/FK modes, rebuild, reset, and cleanup.
- Improve rig-state validation and user feedback.
- Freeze a stable rigging API before expanding into physics.

## Phase B — Curve and rig integration

### v2.1.0 — Spline IK / curve-driven rig
- Explore a Spline IK workflow for deform bones.
- Define the relationship between the independent curve rig and the armature rig.

### v2.1.1 — Curve / bone synchronization
- Synchronize curve edits and rig deformation with explicit ownership rules.
- Avoid circular dependency and duplicate refresh work.

### v2.1.2 — Dynamic path controls
- Add higher-level path handles and controlled deformation workflows.
- Keep normal Blender transform tools unaffected.

### v2.2.0 — Multi-controller animation system
- Add reusable controller layouts and animation-friendly controls.
- Improve action naming, keyframe organization, and rig reset.

## Phase C — Physics and simulation

### v2.3.0 — Rope physics foundation
- Design a non-destructive simulation layer and cache lifecycle.
- Define simulation settings and fallback behavior.

### v2.3.1 — Gravity and collision
- Add gravity and collision handling with clear performance controls.

### v2.3.2 — Elasticity, tension, and damping
- Add controllable physical response and stable parameter ranges.

### v2.4.0 — Rig / physics integration
- Combine rig-driven animation with simulation in a predictable bake workflow.

## Phase D — Production workflow

### v2.5.0 — Material expansion
- Expand procedural material controls and reusable presets.

### v2.6.0 — Cross-sections and weave patterns
- Add additional rope profiles and configurable braid / weave structures.

### v2.7.0 — Cache and bake management
- Improve cache versioning, bake status, invalidation, and recovery.

### v2.8.0 — Export workflow
- Add robust export options for meshes and animation.

### v3.0.0 — Professional rope production workspace
- Consolidate modeling, rigging, simulation, materials, caching, and export into a cohesive production workflow.

## Development principles

1. Preserve existing working functions unless a change is required and documented.
2. Keep major feature panels collapsible when not in use.
3. Add regression tests for curve refresh and viewport transform behavior before adding more rig complexity.
4. Separate editable animation from baked output and make destructive operations explicit.
5. Do not mark a feature complete until it passes Blender runtime testing.
