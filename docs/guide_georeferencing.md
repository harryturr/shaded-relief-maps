# Georeferencing Guide for Vintage Maps

Before you can create a 3D relief map, your vintage map needs to know where it belongs in the world. This process is called **Georeferencing**.

## Tools Needed
*   **QGIS** (Free & Open Source GIS Software): [Download Here](https://qgis.org/en/site/forusers/download.html)
*   **Your Vintage Map** (Scanned image: JPG, PNG, TIF)
*   **Reference Data**: OpenStreetMap (built into QGIS) or a Satellite layer.

## Step-by-Step Workflow

### 1. Open QGIS and Load Reference Map
1.  Open QGIS.
2.  In the **Browser** panel (usually on the left), expand **XYZ Tiles**.
3.  Double-click **OpenStreetMap**. This will load a world map.
4.  Zoom into the area your vintage map covers.

### 2. Open the Georeferencer
1.  Go to the top menu: **Layer** > **Georeferencer...** (In older versions it might be under *Raster* > *Georeferencer*).
2.  A new window will pop up.

### 3. Load Your Map
1.  In the Georeferencer window, click the **Open Raster** icon (top left, looks like a checkerboard).
2.  Select your vintage map image.

### 4. Add Control Points (GCPs)
This is where you match points on the old map to the real world.
1.  Click the **Add Point** icon (yellow star/dot).
2.  Click a distinct feature on your **vintage map** (e.g., a street intersection, a bridge, a sharp bend in a river).
3.  A dialog will ask for coordinates. Click the button **From Map Canvas**.
4.  The window will minimize. Click the **exact same location** on the **OpenStreetMap** in the main QGIS window.
5.  Click **OK**.
6.  **Repeat this at least 4-6 times.** Spread the points out around the corners and center of the map.

### 5. Transformation Settings
1.  Click the **Transformation Settings** icon (yellow gear).
2.  **Transformation type**: `Polynomial 1` (good for general fit) or `Helmert`.
3.  **Resampling method**: `Cubic` (smoother) or `Nearest Neighbour` (preserves exact pixels).
4.  **Target SRS**: `EPSG:3857` (Pseudo-Mercator - matches OpenStreetMap) or `EPSG:4326` (WGS 84).
5.  **Output Raster**: Choose where to save the new, georeferenced file (e.g., `my_map_georeferenced.tif`).
6.  Check **Load in QGIS when done**.
7.  Click **OK**.

### 6. Run Georeferencing
1.  Click the **Start Georeferencing** icon (green play button).
2.  Once finished, your map will appear in the main QGIS window, perfectly aligned with the world!

### 7. Cropping (Clipping) Your Data
For the 3D process to work best, your **Vintage Map** and your **DEM** (Elevation Data) need to cover the exact same area.

1.  **Open Processing Toolbox**: Go to **Processing** > **Toolbox** (or Ctrl+Alt+T).
2.  **Search**: Type "Clip raster by extent".
3.  **Double-click** the tool **Clip raster by extent** (under GDAL > Raster extraction).
4.  **Configure for the DEM**:
    *   **Input layer**: Select your **DEM** layer.
    *   **Clipping extent**: Click the `...` button > **Calculate from Layer** > Select your **Georeferenced Map** layer.
    *   *Tip: This ensures the DEM is cut to exactly match your map.*
    *   **Output file**: Save as `dem_clipped.tif`.
5.  **Configure for the Map** (Optional but recommended):
    *   If your map has messy borders, you can use the **Draw on Canvas** option for the Clipping extent to select just the clean part of the map.
    *   **Important**: If you crop the map manually, you must then crop the DEM to that **new map's extent**.

## Next Steps
Now that you have `map_georeferenced.tif` and `dem_clipped.tif` (perfectly aligned):
1.  Use the **Blender Script** or **Python Previewer** in this toolkit to generate your 3D masterpiece!
