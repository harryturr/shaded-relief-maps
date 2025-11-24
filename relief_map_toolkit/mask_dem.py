import rasterio
import numpy as np
import sys
import argparse

def mask_dem(input_path, output_path, margin_px=None, margin_pct=None, bounds=None):
    """
    Masks the borders of a DEM with 0 (flat), keeping the center data.
    """
    print(f"Processing {input_path}...")
    
    with rasterio.open(input_path) as src:
        profile = src.profile
        data = src.read(1)
        height, width = data.shape
        
        print(f"Original Size: {width}x{height}")
        
        # Create a mask of zeros (flat)
        # We'll start with a copy of the data, then zero out the regions we don't want.
        # Actually, safer to start with zeros and copy the ROI? 
        # No, easier to zero out the borders.
        
        masked_data = data.copy()
        
        # Calculate ROI (Region of Interest) - The part to KEEP
        # Everything OUTSIDE this will be 0.
        
        x_start, y_start = 0, 0
        x_end, y_end = width, height
        
        if bounds:
            # bounds = [x, y, w, h] (pixels)
            x, y, w, h = bounds
            x_start = max(0, int(x))
            y_start = max(0, int(y))
            x_end = min(width, int(x + w))
            y_end = min(height, int(y + h))
            print(f"Using custom bounds: x={x_start}, y={y_start}, w={w}, h={h}")
            
        elif margin_px:
            m = int(margin_px)
            x_start = m
            y_start = m
            x_end = width - m
            y_end = height - m
            print(f"Using pixel margin: {m}px")
            
        elif margin_pct:
            mp = float(margin_pct) / 100.0
            mx = int(width * mp)
            my = int(height * mp)
            x_start = mx
            y_start = my
            x_end = width - mx
            y_end = height - my
            print(f"Using percentage margin: {margin_pct}% ({mx}px x, {my}px y)")
            
        # Apply Mask
        # Set top area to 0
        masked_data[0:y_start, :] = 0
        # Set bottom area to 0
        masked_data[y_end:, :] = 0
        # Set left area to 0
        masked_data[:, 0:x_start] = 0
        # Set right area to 0
        masked_data[:, x_end:] = 0
        
        print("Mask applied.")
        
        # Save
        with rasterio.open(output_path, 'w', **profile) as dst:
            dst.write(masked_data, 1)
            print(f"Saved masked DEM to: {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Mask borders of a DEM (set to 0/flat).")
    parser.add_argument("input", help="Input DEM file")
    parser.add_argument("output", help="Output DEM file")
    
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--margin-px", type=int, help="Margin size in pixels")
    group.add_argument("--margin-pct", type=float, help="Margin size in percentage (0-50)")
    group.add_argument("--bounds", nargs=4, type=int, metavar=('X', 'Y', 'W', 'H'), help="Keep region: X Y Width Height (pixels)")
    
    args = parser.parse_args()
    
    mask_dem(args.input, args.output, margin_px=args.margin_px, margin_pct=args.margin_pct, bounds=args.bounds)
