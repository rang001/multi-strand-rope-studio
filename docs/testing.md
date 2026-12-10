# Testing and Known Limitations

## Verification status

The source metadata declares Blender 5.0.0 as the target. This documentation pass inspected the submitted source structure and feature implementations. It did **not** execute the add-on inside Blender, and no Blender runtime test result is claimed here.

## Required regression checklist

### Modeling
- [ ] Build a default rope with 1, 3, and 12 strands.
- [ ] Change rope length, twist, growth, sampling, and subdivision.
- [ ] Change per-strand length, radius, helix, and phase independently.
- [ ] Confirm switching between model entries does not cross-edit objects.

### Curve rig
- [ ] Create a control curve from an existing target curve.
- [ ] Move several control points in one edit session.
- [ ] Finish the edit, wait for refresh, and confirm the rope updates.
- [ ] Repeat the edit multiple times in the same session.
- [ ] Test refresh and unbind.
- [ ] Confirm ordinary viewport move / rotate / scale tools remain functional for unrelated objects.
- [ ] Save and reopen the .blend file, then test the binding again.

### Bone rig and controllers
- [ ] Generate a bone chain and inspect its alignment with the rope path.
- [ ] Rebuild weights after changing smoothing.
- [ ] Generate, update, and remove controllers repeatedly.
- [ ] Pose head, tail, and intermediate controllers.
- [ ] Confirm controller bones do not directly deform the mesh and deform bones retain expected weights.
- [ ] Test rebuild and unbind without disturbing unrelated selection or mode state.

### Animation and baking
- [ ] Test all six presets from the configured start frame.
- [ ] Confirm the rope begins at the expected start position and grows in the intended direction.
- [ ] Edit keyframes in the Graph Editor.
- [ ] Bake shape keys, scrub the timeline, save, and reopen.
- [ ] Confirm baking one rope model does not remove another model's animation curves.

### Matrix and materials
- [ ] Generate, update, individually transform, reset, and remove matrix copies.
- [ ] Verify transform-only updates do not unnecessarily rebuild source strand meshes.
- [ ] Apply each material preset and test clear / reapply.
- [ ] Test render visibility and camera/world fallback behavior.

## Known risk areas

- Curve auto-refresh is deferred through a dependency-graph handler and timer. It needs repeated-edit testing in Blender, particularly after multiple transform sessions.
- Blender 5.0 Action data uses a layered API; the source includes compatibility helpers, but animation keyframe and bake behavior still requires runtime verification.
- Rig operations change object mode and selection during execution; the source attempts to restore prior state, which must be tested in varied editor and mode contexts.
- Heavy path sampling, strand counts, and matrix counts can increase mesh generation time and scene memory use.

Please report issues with Blender version, exact reproduction steps, console traceback, and a minimal .blend file when possible.
