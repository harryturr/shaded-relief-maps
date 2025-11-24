# Relief Map Toolkit Walkthrough

I have created a toolkit to help create vintage shaded relief maps.

## Toolkit Contents

### Scripts
Located in `relief_map_toolkit/`:

1.  **[`blender_setup.py`](relief_map_toolkit/blender_setup.py)**: The core automation script.
    *   **Usage**: Open Blender, go to the Scripting tab, open this file, update the `DEM_PATH` and `MAP_PATH` variables at the bottom, and run it.
    *   **What it does**: Automatically imports your map and elevation data, sets up the 3D displacement, applies the texture, and configures lighting/camera for a "cinematic" look.

2.  **[`generate_preview.py`](relief_map_toolkit/generate_preview.py)**: A quick 2D previewer.
    *   **Usage**: Run `python3 relief_map_toolkit/generate_preview.py` (after editing the paths in the file).
    *   **What it does**: Uses Python libraries to simulate the 3D effect in 2D. Great for checking if your Map and DEM align correctly before opening Blender.

### Documentation
Located in `docs/`:

1.  **[`guide_georeferencing.md`](docs/guide_georeferencing.md)**: A step-by-step guide.
    *   **Usage**: Read this if your vintage map is just a plain image file. It explains how to use QGIS to align it with the real world so it matches the elevation data.

2.  **[`guide_data_sources.md`](docs/guide_data_sources.md)**: Where to find the data.
    *   **Usage**: Read this to find out where to download DEMs for Sweden (Arvika) and the rest of the world.

## How to Start
1.  **Get your Data**: You need a vintage map image and a DEM (Digital Elevation Model) GeoTIFF. Check [`docs/guide_data_sources.md`](docs/guide_data_sources.md).
2.  **Georeference**: Follow [`docs/guide_georeferencing.md`](docs/guide_georeferencing.md) to align your map.
3.  **Preview**: Update paths in [`relief_map_toolkit/generate_preview.py`](relief_map_toolkit/generate_preview.py) and run it to see if things look right.
4.  **Render**: Open Blender, load [`relief_map_toolkit/blender_setup.py`](relief_map_toolkit/blender_setup.py), update paths, and hit Run!

## Examples
Check the `examples/` directory for sample files:
- `example_map_georeferenced.tif`
- `example_map_dem.tif`
- `example_map_shaded_relief.png`
