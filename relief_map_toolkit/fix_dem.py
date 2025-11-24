import rasterio
import numpy as np
import argparse
import sys

def fix_dem(input_path, output_path):
    print(f"Processing {input_path}...")
    
    with rasterio.open(input_path) as src:
        profile = src.profile
        data = src.read(1)
        nodata = src.nodata
        
        print(f"Original NoData value: {nodata}")
        print(f"Data range before: {data.min()} to {data.max()}")
        
        # Replace NoData with 0
        replaced_count = 0
        if nodata is not None:
            mask = (data == nodata)
            replaced_count += np.sum(mask)
            data = np.where(mask, 0, data)
        
        # Also replace any remaining -32768 just in case
        mask_manual = (data == -32768)
        replaced_count += np.sum(mask_manual)
        data = np.where(mask_manual, 0, data)
        
        print(f"Replaced {replaced_count} pixels with value 0.")
        
        # Update profile to remove NoData or set it to None (since we want 0 to be valid elevation)
        # Or we can keep 0 as valid data.
        profile.update(nodata=None)
        
        print(f"Data range after: {data.min()} to {data.max()}")
        
        with rasterio.open(output_path, 'w', **profile) as dst:
            dst.write(data, 1)

    print(f"Saved fixed DEM to {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fix DEM by replacing NoData values with 0.")
    parser.add_argument("input_path", help="Path to the input DEM file")
    parser.add_argument("output_path", help="Path to the output fixed DEM file")
    
    args = parser.parse_args()
    
    fix_dem(args.input_path, args.output_path)
