import subprocess
import sys
import os
import re

def get_min_max(dem_path):
    """
    Uses gdalinfo to extract the computed minimum and maximum values of the raster.
    """
    try:
        # Run gdalinfo -stats to ensure statistics are computed
        subprocess.run(["gdalinfo", "-stats", dem_path], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Run gdalinfo to get the output
        result = subprocess.run(["gdalinfo", dem_path], check=True, stdout=subprocess.PIPE, text=True)
        output = result.stdout
        
        # Regex to find Min=..., Max=... or Minimum=..., Maximum=...
        # Pattern matches: "Minimum=-19.000, Maximum=134.000" or "Min=39.500 Max=475.492"
        min_match = re.search(r"Minimum=([-\d\.]+)", output)
        max_match = re.search(r"Maximum=([-\d\.]+)", output)
        
        if not min_match or not max_match:
            # Try alternative format
            min_match = re.search(r"Min=([-\d\.]+)", output)
            max_match = re.search(r"Max=([-\d\.]+)", output)
            
        if min_match and max_match:
            return float(min_match.group(1)), float(max_match.group(1))
        else:
            print("Could not parse Min/Max values from gdalinfo.")
            return None, None
            
    except subprocess.CalledProcessError as e:
        print(f"Error running gdalinfo: {e}")
        return None, None

def normalize_dem(input_path, output_path):
    """
    Normalizes the DEM to UInt16 (0-65535) using gdal_translate.
    """
    print(f"Analyzing {input_path}...")
    min_val, max_val = get_min_max(input_path)
    
    if min_val is None or max_val is None:
        print("Failed to determine min/max values. Aborting.")
        return

    print(f"Detected Range: Min={min_val}, Max={max_val}")
    
    # Construct gdal_translate command
    # gdal_translate -ot UInt16 -scale min max 0 65535 input output
    cmd = [
        "gdal_translate",
        "-ot", "UInt16",
        "-scale", str(min_val), str(max_val), "0", "65535",
        input_path,
        output_path
    ]
    
    print(f"Running: {' '.join(cmd)}")
    
    try:
        subprocess.run(cmd, check=True)
        print(f"Successfully created normalized DEM: {output_path}")
        print("You can now use this file in Blender with default displacement settings.")
    except subprocess.CalledProcessError as e:
        print(f"Error running gdal_translate: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python normalize_dem.py <input_dem.tif> [output_dem.tif]")
        sys.exit(1)
        
    input_file = sys.argv[1]
    
    if len(sys.argv) >= 3:
        output_file = sys.argv[2]
    else:
        base, ext = os.path.splitext(input_file)
        output_file = f"{base}_normalized{ext}"
        
    if not os.path.exists(input_file):
        print(f"Error: File not found: {input_file}")
        sys.exit(1)
        
    normalize_dem(input_file, output_file)
