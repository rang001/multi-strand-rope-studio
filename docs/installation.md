# Installation

## Requirements

- Blender **5.0.0** is the target declared in the add-on metadata.
- The add-on is distributed as a single Python `.py` file.

## Install from Disk

1. Save the add-on Python file to a local folder.
2. Open Blender.
3. Go to **Edit → Preferences → Add-ons**.
4. Choose **Install from Disk** (the exact button label may vary by Blender version).
5. Select the add-on `.py` file.
6. Enable **Multi-Strand Rope Studio** in the add-on list.
7. In the 3D Viewport, press **N** and open the **绳索工具** tab.

## First run

1. Start with a new scene or a saved copy of your project.
2. Create a rope model and select a target Curve object, or use the generated default path.
3. Build / refresh the strands.
4. Adjust global and per-strand parameters.
5. Save the .blend file before trying rigging, animation presets, or baking.

## Upgrade

1. Save a backup of the .blend project.
2. Disable or remove the previous add-on version.
3. Install the new `.py` file.
4. Restart Blender if the add-on does not reload cleanly.
5. Reopen a test scene and verify model references, rig objects, and animation before continuing production.

## Troubleshooting

- If the sidebar tab is missing, confirm the add-on is enabled and that the 3D Viewport is active.
- If a model does not update, use the explicit Build / Refresh action.
- If Blender reports a Python exception, capture the complete traceback and the steps that triggered it.
