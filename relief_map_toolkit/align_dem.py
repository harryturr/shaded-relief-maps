import argparse
import subprocess
import os
import sys

def get_image_size(path):
    """Gets the width and height of an image using gdalinfo."""
    try:
        result = subprocess.run(
            ['gdalinfo', path], 
            capture_output=True, 
            text=True, 
            check=True
        )
        for line in result.stdout.split('\n'):
            if "Size is" in line:
                # Format: Size is 1234, 5678
                parts = line.replace("Size is", "").strip().split(',')
                return int(parts[0]), int(parts[1])
    except subprocess.CalledProcessError as e:
        print(f"Error reading {path}: {e}")
        sys.exit(1)
    return None

def align_dem(dem_path, map_path, output_path):
    """
    Aligns the DEM to the Map's CRS and dimensions using gdalwarp.
    """
    print(f"Reading dimensions from Map: {map_path}")
    width, height = get_image_size(map_path)
    print(f"Target Size: {width}x{height}")

    print(f"Reprojecting {dem_path} to match {map_path}...")
    
    # Construct gdalwarp command
    # -t_srs EPSG:3857 : Target CRS (Web Mercator, standard for most maps)
    # -ts width height : Force target size
    # -r bilinear : Resampling method
    cmd = [
        'gdalwarp',
        '-t_srs', 'EPSG:3857',
        '-ts', str(width), str(height),
        '-r', 'bilinear',
        '-overwrite',
        dem_path,
        output_path
    ]
    
    try:
        subprocess.run(cmd, check=True)
        print(f"Success! Aligned DEM saved to: {output_path}")
    except subprocess.CalledProcessError as e:
        print(f"Error running gdalwarp: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Align a DEM to match a Map's CRS and dimensions.")
    parser.add_argument("dem_path", help="Path to the source DEM file")
    parser.add_argument("map_path", help="Path to the reference Map file")
    parser.add_argument("output_path", help="Path to save the aligned DEM")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.dem_path):
        print(f"Error: DEM file not found at {args.dem_path}")
    elif not os.path.exists(args.map_path):
        print(f"Error: Map file not found at {args.map_path}")
    else:
        align_dem(args.dem_path, args.map_path, args.output_path)
