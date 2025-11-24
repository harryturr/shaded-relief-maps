# Data Sources Guide

To create a great relief map, you need great elevation data (DEM).

## For Sweden (Arvika) - Recommended Source
**Lantmäteriet (The Swedish Mapping Authority)** offers excellent open data, including 1-meter resolution DEMs!

### How to Download from Lantmäteriet
1.  Go to the **[Lantmäteriet Open Data Page](https://www.lantmateriet.se/en/geodata/open-data/)**.
2.  Look for **"Markhöjdmodell Nedladdning"** (Elevation Model Download) or similar.
3.  You might need to create a free account or use their FTP/Download service.
4.  **Note**: Their interface can sometimes be in Swedish. Look for "Hämta" (Download) or "Öppna data".
5.  **File Format**: Look for **GeoTIFF** or **Grid** files.

### Alternative: Lantmäteriet's FTP
Sometimes they provide direct FTP access. Check their "Geodata for Research/Education" if you are a student, but for general public, stick to the Open Data portal.

## Global Sources (Easier Access)
If you find the Swedish site confusing, you can use global sources (lower resolution but easier).

### 1. SRTM Downloader (QGIS Plugin) - Easiest
**Fixing the "Blank Screen":**
1.  Open QGIS.
2.  In the **Browser Panel** (left side), double-click **XYZ Tiles** > **OpenStreetMap**.
    *   *Now you should see the world map instead of white space.*
3.  Use the **Zoom** tool (magnifying glass) or scroll wheel to find **Arvika, Sweden**.
    *   *Tip: Type "Arvika" in the "Locator Bar" at the bottom left of the screen and hit Enter to jump there.*

**Using the Plugin:**
1.  Zoom in so Arvika fills your screen (this determines what gets downloaded).
2.  Click the **SRTM Downloader** icon in the toolbar (looks like a grid with a down arrow).
3.  A dialog appears. Click **"Set canvas extent"**.
4.  Click **Download**.
5.  It will ask for your **NASA Earthdata** username/password. Enter them.
6.  The DEM will download and appear as a grey layer on your map!

### 2. USGS EarthExplorer
1.  Go to [earthexplorer.usgs.gov](https://earthexplorer.usgs.gov/).
2.  Search for "Arvika, Sweden".
3.  Under **Data Sets**, look for **Digital Elevation** > **SRTM** > **SRTM 1 Arc-Second Global**.
4.  Download the **GeoTIFF**.

### 3. Copernicus DEM (GLO-30) - Best for High Latitudes & Missing Tiles
If you are working north of 60°N (like parts of Sweden/Norway) or find missing tiles in SRTM:
1.  **SRTM has limits**: It only covers 60°N to 56°S.
2.  **Use Copernicus DEM**: It covers the whole world and is often better quality.
3.  **How to get it**:
    *   **OpenTopography Plugin** (QGIS): Install this plugin, get a free API key from their site, and choose "Copernicus GLO-30".
    *   **Website**: Go to [OpenTopography](https://portal.opentopography.org/), select your area, and download.

### 4. ALOS World 3D (AW3D30)
Another excellent global option if SRTM or Copernicus aren't working for you. Available through OpenTopography as well.

## Summary for Arvika
*   **Best Quality**: Lantmäteriet (1m resolution).
*   **Easiest Global**: Copernicus DEM via OpenTopography (30m, no holes).
*   **Classic**: SRTM (30m), but watch out for missing tiles north of 60°N.

For a vintage map, **30m resolution** is often enough because you don't want too much noisy detail distracting from the map art.

# notes
- used srtm for denmark
- used opentopography copernicus 30 for sweden
