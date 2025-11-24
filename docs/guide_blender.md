# Blender Rendering Guide

This guide explains how to use the `blender_setup.py` script to render your relief map and how to troubleshoot common issues.

## 1. Running the Script
1.  Open **Blender**.
2.  Go to the **Scripting** tab (top menu).
3.  Click **Open** and select `relief_map_toolkit/blender_setup.py`.
4.  **Important**: Ensure the `DEM_PATH` and `MAP_PATH` variables at the bottom of the script match your files.
5.  Click the **Run Script** button (play icon).

## 2. Adjusting the Look
Once the script runs, you can tweak the result in the viewport.

### Displacement Strength (Height)
If the mountains look too flat or too spiky:
1.  Select the **Relief_Map_Plane** object.
2.  Go to the **Modifier Properties** tab (blue wrench icon).
3.  Find the **Displacement** modifier.
4.  Adjust the **Strength** value.
    *   Lower (e.g., 0.2) = Flatter terrain.
    *   Higher (e.g., 1.5) = More dramatic peaks.

### Lighting
The script sets up a "Sun" light. To change the shadow direction:
1.  Select the **Light** object in the Outliner.
2.  Press `R` to rotate it, or use the **Object Properties** tab (orange square icon) to change the Rotation X/Y/Z values.
3.  You can also adjust the **Strength** in the **Data Properties** tab (green lightbulb icon).

## 3. Troubleshooting

### Plane Disappears / Map is Invisible
**Symptoms**: After running the script, the plane disappears from the viewport, or you see nothing but the background.
**Cause**: Your DEM file is likely in **Float32** format with raw elevation values (e.g., 0 to 500 meters). Blender's displacement modifier interprets these values literally as Blender Units. If your camera is at Z=10 and the terrain is displaced by 500 units, it will be far above the camera and invisible.
**Solution**: Normalize the DEM to a **UInt16** range (0-65535).

**Automated Fix**:
Use the included `normalize_dem.py` script. It automatically detects the min/max elevation and converts the file.

```bash
python relief_map_toolkit/normalize_dem.py /path/to/your/dem.tif
```
This will create a `_normalized.tif` file. Update your `blender_setup.py` to use this new file.

**Manual Fix (GDAL)**:
If you prefer using GDAL directly:
```bash
# Find min/max first
gdalinfo -stats your_dem.tif

# Convert (replace min/max with your values)
gdal_translate -ot UInt16 -scale [min] [max] 0 65535 input.tif output_normalized.tif
```

### Water is Black / Missing / "Holes" in the Map
**Symptoms**: The water areas look like deep black pits or the map is distorted.
**Cause**: Your DEM file likely has "No Data" values (often -32768) for water, which Blender interprets as an extremely deep hole.
**Solution**:
1.  Use the included `fix_dem.py` script to replace these values with 0.
2.  Open `relief_map_toolkit/fix_dem.py` and update the paths.
3.  Run it:
    ```bash
    python relief_map_toolkit/fix_dem.py
    ```
4.  Update `blender_setup.py` to point to the new `_fixed.tif` file.
5.  Run the Blender script again.

### Map Looks Blocky / Low Resolution
**Cause**: The subdivision level is too low for the render.
**Solution**:
1.  Select the **Relief_Map_Plane**.
2.  In the **Modifier Properties**, find the **Subdivision** modifier.
3.  Increase **Render** levels (default is usually 8 or higher for final renders).
4.  **Note**: Increasing viewport levels will slow down Blender.

## 4. Advanced: Creating a Flat Border
If you want the map to extend beyond the mountains (creating a flat border around the relief), you can "mask" the DEM. This keeps the image size the same (so it aligns with the map) but sets the edges to 0 height.

Use the `mask_dem.py` script:

```bash
# Option 1: 10% border on all sides
python relief_map_toolkit/mask_dem.py input_dem.tif masked_dem.tif --margin-pct 10

# Option 2: Specific pixel margin (e.g., 500 pixels)
python relief_map_toolkit/mask_dem.py input_dem.tif masked_dem.tif --margin-px 500

# Option 3: Custom Rectangle (Keep this part, flatten the rest)
# Format: X Y Width Height (in pixels)
# You can find these coordinates using GIMP or an image viewer.
python relief_map_toolkit/mask_dem.py input_dem.tif masked_dem.tif --bounds 1000 500 4000 3000
```

Then use `masked_dem.tif` in your Blender script.

Then use `masked_dem.tif` in your Blender script.

## 5. Interactive DEM Editor (UI)
For more control, use the graphical editor to draw masks, crop to custom shapes, and erase unwanted elevation data.

Run the editor:
```bash
python relief_map_toolkit/dem_editor.py
```

**How to use:**
1.  **Load Files**: Click "Load DEM" (your `.tif`) and "Load Map" (your `.png`/`.jpg`).
2.  **Select Tool**:
    *   **Rectangle**: Drag to select a box.
    *   **Polygon**: Click points to trace a shape (e.g., an island).
    *   **Brush Eraser**: Paint over areas to flatten them (set height to 0).
3.  **Apply Action**:
    *   **Crop to Selection**: Keeps the inside, flattens the outside.
    *   **Erase Selection**: Flattens the inside.
4.  **Save**: Click "Save DEM" to write the new file.

## 6. Rendering
1.  **Test Render**:
    *   Go to **Output Properties** (printer icon).
    *   Set **Resolution %** to **50%**.
    *   Press **F12** to render.
2.  **Final Render**:
    *   Set **Resolution %** back to **100%**.
    *   Press **F12**.
    *   Go to **Image > Save As** to save your final map.
